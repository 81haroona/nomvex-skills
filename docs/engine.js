/* Pure functions. No I/O. */
const Lab = (() => {
  "use strict";
  const labels = /^[a-zA-Z0-9][a-zA-Z0-9._-]{0,79}$/;
  function check(ok) { if (!ok) throw new Error("invalid"); }
  function label(x) { check(typeof x === "string" && labels.test(x)); }
  function fields(x, keys) {
    check(x && typeof x === "object" && !Array.isArray(x));
    check(Object.keys(x).sort().join(" ") === keys);
  }

  // Reject duplicate object keys before interpreting a record. String tokens
  // are decoded so that a Unicode escape cannot obscure a duplicate name.
  function readJSON(raw) {
    check(typeof raw === "string" && new TextEncoder().encode(raw).length <= 131072);
    const data = JSON.parse(raw);
    const stack = [];
    for (const token of raw.matchAll(/"(?:\\.|[^"\\])*"\s*:?|[{}]|-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?/g)) {
      const t = token[0];
      if (/^-?\d/.test(t)) check(/^-?\d+$/.test(t));
      else if (t === "{") stack.push(new Set());
      else if (t === "}") stack.pop();
      else if (t.endsWith(":")) {
        const name = JSON.parse(t.slice(0, -1));
        const keys = stack[stack.length - 1];
        check(keys && !keys.has(name));
        keys.add(name);
      }
    }
    return data;
  }

  function verdict(data) {
    fields(data, "action clients environment events revision");
    const {action, clients, environment, events, revision} = data;
    [action, environment, revision].forEach(label);
    check(Array.isArray(clients) && clients.length && clients.length <= 32);
    clients.forEach(label);
    check(new Set(clients).size === clients.length);
    check(Array.isArray(events) && events.length <= 500);
    let at = null, active = null, seq = 0, failures = [], limited = [];
    let observations = Object.create(null);
    const reset = () => { for (const c of clients) observations[c] = []; };
    reset();
    for (const e of events) {
      const observe = e && e.kind === "observe";
      fields(e, observe ? "action basis client environment kind result revision seq" :
        "environment kind revision seq");
      check(["build","test","activate","observe"].includes(e.kind));
      label(e.revision);
      label(e.environment);
      check(Number.isInteger(e.seq) && e.seq > seq && e.seq <= 2147483647);
      seq = e.seq;
      if (e.kind === "activate" && e.environment === environment) {
        active = e.revision; at = seq; failures = []; limited = []; reset();
      } else if (observe) {
        label(e.client); label(e.action);
        check(["direct","synthetic","stale","incomplete"].includes(e.basis));
        check(["pass","fail"].includes(e.result));
        if (e.action !== action || e.environment !== environment ||
            e.revision !== revision || !clients.includes(e.client)) continue;
        if (e.basis !== "direct") { limited.push(seq); continue; }
        observations[e.client].push(seq);
        if (e.result === "fail") failures.push(seq);
      }
    }
    const missing = clients.filter(c => !observations[c].length);
    const [result, reason] = active && active !== revision ? ["HOLD","different-active-revision"]
      : failures.length ? ["HOLD","failure-in-window"]
      : !active ? ["UNKNOWN","activation-missing"]
      : missing.length ? ["UNKNOWN","observation-missing"]
      : ["SUPPORTED","all-requested-clients-observed"];
    return {verdict:result, reason, activation:at, missing, failures, limited, observations};
  }

  function sample(active, desktop, mobile) {
    check(["live","prior","unconfirmed"].includes(active));
    const data = {revision:"r42", environment:"production", action:"download-receipt",
      clients:["desktop","mobile"], events:[]};
    function add(kind, more = {}) {
      data.events.push({seq:data.events.length+1,kind,revision:data.revision,
        environment:data.environment,...more});
    }
    add("build",{environment:"ci"});
    if (active !== "unconfirmed") add("activate");
    [desktop, mobile].forEach((value,i) => {
      check(["pass","menu","stale","synthetic","retry","fail","none"].includes(value));
      if (value === "none") return;
      const event = {client:data.clients[i],action:value === "menu" ? "open-menu" : data.action,
        result:["retry","fail"].includes(value) ? "fail" : "pass",
        basis:["synthetic","stale"].includes(value) ? value : "direct"};
      add("observe",event);
      if (value === "retry") add("observe",{...event,result:"pass"});
    });
    if (active === "prior") add("activate",{revision:"r41"});
    return data;
  }

  // Each option may be selected at most once. Enumerate every subset.
  function solve(budget, items) {
    const valid = n => Number.isSafeInteger(n) && n >= 0 && n <= 99999;
    check(valid(budget) && Array.isArray(items) && items.length > 0 && items.length <= 4);
    for (const r of items) check(Array.isArray(r) && r.length === 2 && r.every(valid));
    const sets = [];
    for (let mask=0; mask < 2 ** items.length; ++mask) {
      const ids = []; let cost = 0, value = 0;
      items.forEach(([c,v],i) => {
        if (mask & (1 << i)) { ids.push(i); cost += c; value += v; }
      });
      sets.push({ids,cost,value});
    }
    const fits = sets.filter(s => s.cost <= budget);
    const top = Math.max(...fits.map(s => s.value));
    const best = fits.filter(s => s.value === top).sort((a,b) => a.cost - b.cost);
    const next = sets.filter(s => s.value > top).sort((a,b) => a.cost - b.cost)[0];
    return {top,best,feasible:fits.length,checked:sets.length,next:next ? next.cost : null};
  }
  // This is a decision aid for one already-submitted action. It never issues a retry.
  const resumeOptions = [
    ["old","none","active","matched","failed","conflict"],
    ["separate","changed","unclear"],
    ["normal","repeat","over","cap"]
  ];
  function resume(row) {
    check(Array.isArray(row) && row.length === 3);
    resumeOptions.forEach((xs,i)=>check(xs.includes(row[i])));
    const [receipt, impact, limit] = row;
    const job = {old:"STATUS",none:"STATUS",active:"WAIT",matched:"KEEP",failed:"REVIEW",conflict:"BLOCK"}[receipt];
    const prior = {separate:"keep",changed:"recheck",unclear:"map"}[impact];
    const route = {normal:"owner",repeat:"review",over:"replan",cap:"stop"}[limit];
    return {job, prior, route};
  }

  function trial(skillText, prompt, warning, language) {
    check([skillText,prompt,warning,language].every(x=>typeof x==="string"));
    // Leave the worked example out of both trials. The raw Markdown stays intact.
    let instructions = "";
    if (skillText) {
      const body = skillText.split("\n---\n")[1];
      check(body && body.includes("\n## Example\n"));
      instructions = body.split("\n## Example\n")[0].trim()+"\n\n";
    }
    return warning+"\n\n"+instructions+language+"\n\n> "+prompt.replaceAll("\n","\n> ");
  }
  return {readJSON,verdict,sample,solve,resumeOptions,resume,trial};
})();
if (typeof module !== "undefined" && module.exports) module.exports = Lab;
