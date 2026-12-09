/* Two-buffer kinetic model, browser port of the model core (core2.py).
 *
 * This is a FAITHFUL port, not a reimplementation. Three details of the Python
 * are replicated deliberately because they change the answer:
 *   1. an encapsulated agent's depot decays from t = 0 even before release
 *      starts, so dose is lost during a lag rather than held;
 *   2. a bolus agent with a lag starts at zero and has its dose ADDED at the
 *      event, while an encapsulated agent's depot starts loaded regardless;
 *   3. effects of agents on the same target add, and the sum is capped just
 *      below unity inside the pool equations.
 * The free-activator root uses the same 60-step bisection as the Python rather
 * than a faster Newton iteration, so the two cannot disagree on the root.
 */
(function (root) {
  "use strict";
  var LN2 = Math.log(2);

  function freeActivator(S, B1, B2, Kd1, Kd2) {
    if (S <= 0) return 0;
    var lo = 0, hi = S, m, tot, i;
    for (i = 0; i < 60; i++) {
      m = 0.5 * (lo + hi);
      tot = m + B1 * m / (Kd1 + m) + B2 * m / (Kd2 + m);
      if (tot < S) lo = m; else hi = m;
    }
    return 0.5 * (lo + hi);
  }

  // d = {name, dose, t_half, k_rel_t_half|null, lag, target, Emax, EC50, hill}
  function prep(d) {
    return {
      name: d.name, dose: d.dose, ke: LN2 / d.t_half,
      krel: d.k_rel_t_half ? LN2 / d.k_rel_t_half : null,
      lag: d.lag || 0, target: d.target || null,
      Emax: d.Emax || 0, EC50: d.EC50 || 1, hill: d.hill || 1
    };
  }
  function eff(d, C) {
    if (C <= 0) return 0;
    var p = Math.pow(C, d.hill);
    return d.Emax * p / (Math.pow(d.EC50, d.hill) + p);
  }

  var DEF = {
    T: 96, B1_0: 1.0, B2_0: 2.0, S_0: 1.8,
    t_half_B1: 2.0, t_half_B2: 12.0, t_half_S: 6.0,
    Kd1: 0.002, Kd2: 0.002,
    hazard_max: 5.0, hazard_K: 0.05, hazard_n: 2.0,
    S_amp: 1.5, alpha: 3.0, step: 0.01
  };

  function run(drugsIn, optIn) {
    var o = {}, k;
    for (k in DEF) o[k] = DEF[k];
    for (k in (optIn || {})) o[k] = optIn[k];
    var drugs = drugsIn.map(prep);

    var k1 = LN2 / o.t_half_B1, k2 = LN2 / o.t_half_B2, kS = LN2 / o.t_half_S;
    var syn1 = k1 * o.B1_0, syn2 = k2 * o.B2_0, synS = kS * o.S_0;

    var idx = {}, n = 0, i;
    for (i = 0; i < drugs.length; i++) { idx[i] = n; n += drugs[i].krel ? 2 : 1; }
    var iB1 = n, iB2 = n + 1, iS = n + 2, iH = n + 3, N = n + 4;

    var y = new Float64Array(N);
    for (i = 0; i < drugs.length; i++)
      y[idx[i]] = (drugs[i].krel || drugs[i].lag === 0) ? drugs[i].dose : 0;
    y[iB1] = o.B1_0; y[iB2] = o.B2_0; y[iS] = o.S_0;

    var dy = new Float64Array(N);
    function rhs(t, y) {
      var eB1 = 0, eB2 = 0, eS = 0, j, C, d;
      for (i = 0; i < N; i++) dy[i] = 0;
      for (i = 0; i < drugs.length; i++) {
        d = drugs[i]; j = idx[i];
        if (d.krel) {
          dy[j] = -d.krel * y[j];
          dy[j + 1] = d.krel * y[j] * (t >= d.lag ? 1 : 0) - d.ke * y[j + 1];
          C = y[j + 1];
        } else { dy[j] = -d.ke * y[j]; C = y[j]; }
        if (d.target) {
          var e = eff(d, C > 0 ? C : 0);
          if (d.target === "B1") eB1 += e;
          else if (d.target === "B2") eB2 += e; else eS += e;
        }
      }
      var B1 = y[iB1] > 0 ? y[iB1] : 0,
          B2 = y[iB2] > 0 ? y[iB2] : 0,
          S  = y[iS]  > 0 ? y[iS]  : 0;
      dy[iB1] = syn1 - k1 * B1 * (1 + o.alpha * Math.min(eB1, 0.99));
      dy[iB2] = syn2 - k2 * B2;
      var B2eff = B2 * (1 - Math.min(eB2, 0.99));
      dy[iS] = synS * (1 + o.S_amp * eS) - kS * S;
      var sf = freeActivator(S, B1, B2eff, o.Kd1, o.Kd2);
      var sp = Math.pow(sf, o.hazard_n);
      dy[iH] = o.hazard_max * sp / (Math.pow(o.hazard_K, o.hazard_n) + sp);
      return dy;
    }

    // bolus agents with a lag are events; integrate between them
    var evs = [];
    for (i = 0; i < drugs.length; i++)
      if (!drugs[i].krel && drugs[i].lag > 0 && drugs[i].lag < o.T) evs.push(drugs[i].lag);
    evs = evs.filter(function (v, j, a) { return a.indexOf(v) === j; }).sort(function (a, b) { return a - b; });
    var segs = [0].concat(evs, [o.T]);

    var trace = { t: [], B1: [], B2: [], S: [], sf: [], H: [] };
    function record(t, y) {
      var B2e = y[iB2], eB2 = 0, j, C, d;
      for (i = 0; i < drugs.length; i++) {
        d = drugs[i]; j = idx[i];
        if (d.target === "B2") { C = d.krel ? y[j + 1] : y[j]; eB2 += eff(d, C > 0 ? C : 0); }
      }
      B2e = y[iB2] * (1 - Math.min(eB2, 0.99));
      trace.t.push(t); trace.B1.push(y[iB1]); trace.B2.push(B2e); trace.S.push(y[iS]);
      trace.sf.push(freeActivator(y[iS], y[iB1], B2e, o.Kd1, o.Kd2));
      trace.H.push(y[iH]);
    }

    var k1a = new Float64Array(N), k2a = new Float64Array(N),
        k3a = new Float64Array(N), k4a = new Float64Array(N), tmp = new Float64Array(N);
    var sampleEvery = Math.max(1, Math.round(0.25 / o.step));   // ~4 samples per hour
    var count = 0;
    record(0, y);

    for (var s = 0; s < segs.length - 1; s++) {
      var a = segs[s], b = segs[s + 1];
      for (i = 0; i < drugs.length; i++)
        if (!drugs[i].krel && drugs[i].lag > 0 && Math.abs(drugs[i].lag - a) < 1e-9)
          y[idx[i]] += drugs[i].dose;
      var steps = Math.max(1, Math.ceil((b - a) / o.step)), h = (b - a) / steps, t = a, m;
      for (var st = 0; st < steps; st++) {
        var r = rhs(t, y);              for (m = 0; m < N; m++) { k1a[m] = r[m]; tmp[m] = y[m] + 0.5 * h * k1a[m]; }
        r = rhs(t + 0.5 * h, tmp);      for (m = 0; m < N; m++) { k2a[m] = r[m]; tmp[m] = y[m] + 0.5 * h * k2a[m]; }
        r = rhs(t + 0.5 * h, tmp);      for (m = 0; m < N; m++) { k3a[m] = r[m]; tmp[m] = y[m] + h * k3a[m]; }
        r = rhs(t + h, tmp);            for (m = 0; m < N; m++) { k4a[m] = r[m];
          y[m] += h / 6 * (k1a[m] + 2 * k2a[m] + 2 * k3a[m] + k4a[m]); }
        t += h; count++;
        if (count % sampleEvery === 0) record(t, y);
      }
    }
    record(o.T, y);
    return { killed: 1 - Math.exp(-y[iH]), H: y[iH], trace: trace };
  }

  var API = { run: run, freeActivator: freeActivator, LN2: LN2, DEF: DEF };
  if (typeof module !== "undefined" && module.exports) module.exports = API;
  root.TwoBuffer = API;
})(typeof globalThis !== "undefined" ? globalThis : this);
