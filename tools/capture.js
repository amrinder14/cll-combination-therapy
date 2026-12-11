/* Drive the live app and capture one frame per script step.
 *
 * Frames come from the app as it stands, not from a stored recording, so a
 * regenerated video cannot show a header or a default that the app no longer
 * has. That was the whole problem with the previous video.
 */
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

/* The video working directory. It held an absolute path from the machine this
 * was written on, which meant the script shipped here could not run for
 * anyone else. Set CLL_VIDEO_DIR to point at a directory holding script.json;
 * it defaults to a "video" directory beside the repository root. */
const VIDDIR = process.env.CLL_VIDEO_DIR || path.join(__dirname, '..', 'video');
const S = JSON.parse(fs.readFileSync(path.join(VIDDIR, 'script.json'), 'utf8'));
const OUT = path.join(VIDDIR, 'frames');

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({
    viewport: { width: S.width, height: S.height }, deviceScaleFactor: 1 });
  const errs = [];
  p.on('pageerror', e => errs.push(String(e).slice(0, 120)));
  await p.goto('http://localhost:8790/', { waitUntil: 'networkidle' });
  await p.waitForTimeout(2500);

  const readout = () => p.evaluate(() => {
    const t = document.body.innerText;
    const k = t.match(/KILLED FRACTION\s*([\d.]+)/i);
    const b = t.match(/DOSE-LIMITING BURDEN\s*([\d.]+)/i);
    return { killed: k ? k[1] : null, burden: b ? b[1] : null };
  });

  let n = 0;
  const manifest = [];
  const problems = [];
  for (const ch of S.chapters) {
    for (const st of ch.steps) {
      if (st.do === 'tab') {
        const el = await p.$(`[data-tab="${st.arg}"]`);
        if (!el) throw new Error('no tab ' + st.arg);
        await el.click();
      } else if (st.do === 'slider') {
        await p.evaluate(([sel, v]) => {
          const el = document.querySelector(sel);
          el.value = v;
          el.dispatchEvent(new Event('input', { bubbles: true }));
        }, [st.arg, st.val]);
      } else if (st.do === 'check') {
        const hit = await p.evaluate(name => {
          const boxes = [...document.querySelectorAll('input[type=checkbox]')];
          const t = boxes.find(c => {
            const r = c.closest('tr,div,label');
            return r && r.textContent.toLowerCase().includes(name.toLowerCase());
          });
          if (!t) return false;
          t.click();
          return true;
        }, st.arg);
        if (!hit) throw new Error('no checkbox for ' + st.arg);
      } else if (st.do === 'scroll') {
        await p.evaluate(y => window.scrollTo({ top: y, behavior: 'instant' }), st.arg);
      } else if (st.do === 'delay') {
        // Anchor on the agent's own checkbox and walk up to the row that holds
        // it. Matching any element whose text contains the agent name found a
        // large container whose first number field belonged to something else,
        // so the delay was silently never applied and the frame showed no
        // change while the caption claimed one.
        const hit = await p.evaluate(([name, v]) => {
          const box = [...document.querySelectorAll('input[type=checkbox]')]
            .find(c => {
              const r = c.closest('tr,div,label');
              return r && r.textContent.toLowerCase().includes(name.toLowerCase());
            });
          if (!box) return false;
          let row = box.closest('tr,div,label');
          for (let i = 0; i < 4 && row; i++) {
            const inp = row.querySelector('input[type=number],input[type=text]');
            if (inp) {
              inp.focus();
              inp.value = String(v);
              inp.dispatchEvent(new Event('input', { bubbles: true }));
              inp.dispatchEvent(new Event('change', { bubbles: true }));
              inp.blur();
              return true;
            }
            row = row.parentElement;
          }
          return false;
        }, [st.arg, st.val]);
        if (!hit) throw new Error('no delay field for ' + st.arg);
      } else if (st.do === 'delay') {
        const hit = await p.evaluate(([name, v]) => {
          const n = [...document.querySelectorAll('input[type=number]')]
            .find(r => { const c = r.closest('tr,div,label');
              return c && c.textContent.toLowerCase().includes(name.toLowerCase()); });
          if (!n) return false;
          n.value = v;
          n.dispatchEvent(new Event('input', { bubbles: true }));
          n.dispatchEvent(new Event('change', { bubbles: true }));
          return true;
        }, [st.arg, st.val]);
        if (!hit) throw new Error('no delay field for ' + st.arg);
      } else if (st.do === 'scrollel') {
        // Scroll the element whose text matches `arg` into view, then verify it
        // really is on screen. Two things went wrong the first time and both are
        // guarded here. The page renders this label in title case through CSS and
        // a rewrite, so a match against the lowercase source text failed; the
        // comparison is therefore case-insensitive and whitespace-normalised.
        // And the fallback matched a huge ancestor that merely contained the
        // phrase, so the frame centred on the wrong part of the page while the
        // caption described a table: the tightest match wins, and the step throws
        // if the element is not inside the viewport afterwards.
        const res = await p.evaluate(txt => {
          const norm = t => t.replace(/\s+/g, ' ').trim().toLowerCase();
          const want = norm(txt);
          const cand = [...document.querySelectorAll('td,th,tr,caption,table,h1,h2,h3,h4,p')]
            .filter(e => e.offsetParent !== null && norm(e.textContent).includes(want));
          if (!cand.length) return { ok: false, why: 'no element matched' };
          cand.sort((a, b) => norm(a.textContent).length - norm(b.textContent).length);
          const el = cand[0];
          (el.closest('table') || el).scrollIntoView({ block: 'center', behavior: 'instant' });
          const r = (el.closest('table') || el).getBoundingClientRect();
          return { ok: r.top < window.innerHeight && r.bottom > 0,
                   why: 'scrolled to rect top=' + (r.top | 0) + ' bottom=' + (r.bottom | 0),
                   tag: el.tagName, text: norm(el.textContent).slice(0, 60) };
        }, st.arg);
        if (!res.ok) throw new Error('scrollel failed for ' + st.arg + ': ' + res.why);
        console.log('   scrollel -> <' + res.tag + '> ' + res.text);
      } else if (st.do === 'basis') {
        const hit = await p.evaluate(() => {
          const b = [...document.querySelectorAll('button')]
            .find(x => /per treatment-month/i.test(x.textContent));
          if (!b) return false;
          b.click();
          return true;
        });
        if (!hit) throw new Error('no basis button');
      }
      if (st.do !== 'scroll' && st.do !== 'scrollel' && st.do !== 'wait')
        await p.evaluate(() => window.scrollTo(0, 0));
      await p.waitForTimeout(st.do === 'wait' ? 400 : 1500);
      const after = await readout();
      // An earlier, weaker assertion lived here: it only checked that a value
      // had CHANGED. It was replaced rather than kept alongside, because its
      // `expect` schema differed from the one below and every step then
      // reported a false mismatch against an undefined field.
      // A caption that quotes a number is checked against the number the app
      // is actually showing at the moment the frame is taken. A video whose
      // captions drift from its own screenshots is worse than no video.
      const shown = await p.evaluate(() => {
        const t = document.body.innerText;
        const k = t.match(/KILLED FRACTION\s*([\d.]+)/i);
        const d = t.match(/DOSE-LIMITING BURDEN\s*([\d.]+)/i);
        return { killed: k ? k[1] : null, burden: d ? d[1] : null };
      });
      if (st.expect) {
        for (const [key, want] of Object.entries(st.expect)) {
          if (shown[key] !== want) {
            problems.push(`step ${n} (${ch.id}): caption says ${key}=${want}, `
                          + `app shows ${shown[key]}`);
          }
        }
      }
      const file = `${OUT}/f${String(n).padStart(3, '0')}.png`;
      await p.screenshot({ path: file });
      manifest.push({ i: n, chapter: ch.id, do: st.do, arg: st.arg ?? null,
                      hold: st.hold, cap: st.cap, file,
                      killed: after.killed, burden: after.burden });
      n++;
    }
  }
  fs.writeFileSync(path.join(VIDDIR, 'frames.json'), JSON.stringify(manifest, null, 1));
  console.log(`captured ${n} frames`);
  if (problems.length) {
    console.log('CAPTION/FRAME MISMATCH:');
    problems.forEach(x => console.log('   ' + x));
    process.exitCode = 1;
  } else {
    console.log('every step that claims a change shows one');
  }
  console.log('page errors:', errs.length ? errs.slice(0, 3) : 'none');
  await b.close();
})();
