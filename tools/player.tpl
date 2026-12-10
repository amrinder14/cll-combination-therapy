<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Video Guide &middot; Apoptotic Priming in CLL</title>
<style>
:root{--bg:#0e1318;--card:#161c23;--ink:#e4e9ef;--muted:#9aa6b2;--line:#2a333d;--accent:#86b4d8}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
 font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
header{padding:22px 20px 14px;border-bottom:1px solid var(--line)}
h1{margin:0;font-size:20px}
header .sub{color:var(--muted);font-size:14px;margin-top:4px}
.wrap{max-width:1180px;margin:0 auto;padding:20px}
video{width:100%;display:block;background:#000;border-radius:12px;border:1px solid var(--line)}
.bar{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-top:10px;
 color:var(--muted);font-size:13px}
.bar select{background:var(--card);color:var(--ink);border:1px solid var(--line);
 border-radius:7px;padding:5px 8px;font:inherit;font-size:13px}
.panel{background:var(--card);border:1px solid var(--line);border-radius:12px;
 padding:16px 18px;margin-top:18px}
.panel h2{font-size:16px;margin:0 0 10px}
.chapters{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:6px}
.chapters button{background:none;border:1px solid var(--line);color:var(--ink);
 border-radius:8px;padding:8px 10px;text-align:left;cursor:pointer;font:inherit;font-size:13px}
.chapters button:hover{border-color:var(--accent)}
.chapters button[aria-current="true"]{border-color:var(--accent);background:#1b2430}
.chapters b{color:var(--accent);margin-right:8px;font-variant-numeric:tabular-nums}
.dl a{display:inline-block;background:#1f2a3b;border:1px solid var(--line);
 border-radius:8px;padding:10px 14px;color:var(--ink);text-decoration:none;margin-right:8px}
.dl a:hover{border-color:var(--accent)}
.note{color:var(--muted);font-size:13px;margin-top:10px}
a{color:var(--accent)}
</style></head><body>
<header>
 <h1>Apoptotic Priming in Chronic Lymphocytic Leukemia &middot; Video Guide</h1>
 <div class="sub">What the model claims, what it does not, and how to drive it. Written for a
  reader who knows CLL and has not read the papers.</div>
</header>
<div class="wrap">
 <video id="v" controls preload="metadata" playsinline>
  <source id="src" src="media/video-1080.mp4" type="video/mp4">
{{TRACKS}}
  Your browser cannot play this video. Download it below instead.
 </video>
 <div class="bar">
  <span>{{RUNTIME}}, no spoken narration. Captions carry the commentary.</span>
  <label>Quality
   <select id="q">
    <option value="media/video-1080.mp4" selected>1080p</option>
    <option value="media/video-720.mp4">720p</option>
    <option value="media/video-480.mp4">480p</option>
   </select>
  </label>
 </div>
 <p class="note">Subtitles are available in {{NLANG}} languages; use the player's subtitle
  control to change language or switch them off. Only the English track was written by hand.
  Every other track is machine translation that has not been reviewed by a native speaker, and
  is marked &ldquo;machine&rdquo; in the list for that reason. Where a translated caption and
  the English one disagree, the English one is the record.</p>

 <div class="panel"><h2>Chapters</h2><div class="chapters" id="chap">
{{CHAPTERS}}
 </div></div>

 <div class="panel"><h2>Download</h2>
  <div class="dl"><a href="downloads/CLL-Combination-Therapy_Video_Guide.mp4" download>MP4, 1080p, {{SIZE}}</a></div>
  <p class="note">The downloadable file carries the English captions as an embedded track, so it
   remains readable away from this page.</p>
 </div>

 <div class="panel"><h2>About this recording</h2>
  <p class="note">Every frame is a screenshot of the application as it stands, captured by driving
   the live page rather than taken from a stored recording, so the video cannot show a heading or
   a default the app no longer has. Each caption that quotes a number was checked against the
   number the application was displaying at the moment that frame was taken, and the build fails
   if any of them disagree.</p>
 </div>
</div>
<script>
const v = document.getElementById('v');
const buttons = [...document.querySelectorAll('#chap button')];
buttons.forEach(b => b.addEventListener('click', () => {
  v.currentTime = parseFloat(b.dataset.t); v.play();
}));
v.addEventListener('timeupdate', () => {
  let cur = null;
  for (const b of buttons) if (v.currentTime >= parseFloat(b.dataset.t)) cur = b;
  buttons.forEach(b => b.setAttribute('aria-current', String(b === cur)));
});
// Changing quality reloads the source, so the position and play state are carried
// over by hand. Setting currentTime once on loadedmetadata was not enough: the
// element can reset it while the new source is still being seeked, which put the
// viewer back at the start. The media fragment asks for the position up front and
// the handler confirms it, retrying until the seek sticks.
const q = document.getElementById('q'), src = document.getElementById('src');
q.addEventListener('change', () => {
  const t = v.currentTime, playing = !v.paused;
  src.src = q.value + (t > 0.5 ? '#t=' + t.toFixed(2) : '');
  v.load();
  let tries = 0;
  const restore = () => {
    if (Math.abs(v.currentTime - t) < 0.75 || tries++ > 20) {
      v.removeEventListener('canplay', restore);
      v.removeEventListener('loadedmetadata', restore);
      if (playing) v.play();
      return;
    }
    try { v.currentTime = t; } catch (e) { /* not seekable yet */ }
  };
  v.addEventListener('loadedmetadata', restore);
  v.addEventListener('canplay', restore);
});
</script>
</body></html>
