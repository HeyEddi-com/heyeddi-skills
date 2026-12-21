"""Write video/review-film/index.html from the real logo files. Run with python3."""
import re
from pathlib import Path
KIT = Path(__file__).resolve().parent.parent
word = re.search(r"<svg[^>]*>(.*)</svg>", (KIT/"logo"/"review-wordmark-dark.svg").read_text(), re.S).group(1)
WW = int(re.search(r'viewBox="0 0 (\d+) ', (KIT/"logo"/"review-wordmark-dark.svg").read_text()).group(1))
import sys
sys.path.insert(0, str(KIT / "src"))
from mark_lens import mark_body
ENDMARK = '<g id="mkbody">' + mark_body("#f6f1e9", "#d98283", True, "film", "mkbar") + "</g>"
HTML = '''<!doctype html><html lang="en"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1920, height=1080"/>
<script src="assets/lib/gsap.min.js"></script>
<style>
@font-face{font-family:Inter;font-weight:700;src:url(assets/fonts/inter-latin-700-normal.woff2) format("woff2")}
@font-face{font-family:Inter;font-weight:900;src:url(assets/fonts/inter-latin-900-normal.woff2) format("woff2")}
:root{--ink:#111111;--paper:#f6f1e9;--dark:#161312;--red:#b75b5c;--redd:#d98283;--mutedl:#5d554d;--mutedd:#b4aaa0;--card:rgba(246,241,233,.06)}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1920px;height:1080px;overflow:hidden;background:var(--dark);font-family:Inter,sans-serif}
#root{position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:hidden;background:var(--dark)}
.scene{position:absolute;left:0;top:0;width:1920px;height:1080px}
.dk{background:var(--dark);color:var(--paper)} .pp{background:var(--paper);color:var(--ink)}
.abs{position:absolute;white-space:nowrap}
.big{position:absolute;left:140px;font-weight:900;letter-spacing:-0.02em;line-height:1.04;white-space:nowrap}
.tag{position:absolute;left:140px;top:1000px;font-size:30px;font-weight:700}
.panel{position:absolute;border-radius:24px;background:var(--card)}
.ln{position:absolute;height:26px;border-radius:13px;background:rgba(246,241,233,.16)}
.hit{position:absolute;height:96px;border-radius:16px;display:flex;align-items:center;padding:0 24px;font-size:46px;font-weight:700;color:var(--paper);background:var(--red)}
.bubble{position:absolute;border-radius:20px;background:var(--paper);color:var(--ink);padding:26px 32px;font-size:40px;font-weight:700;line-height:1.25;white-space:normal}
.row{position:absolute;height:150px;border-radius:24px;display:flex;align-items:center;padding:0 48px;font-size:60px;font-weight:700;justify-content:space-between;background:var(--red);color:var(--paper)}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="23.5" data-width="1920" data-height="1080">

<div id="s1" class="scene dk clip" data-start="0" data-duration="4.4" data-track-index="1">
  <div class="big" id="s1a" style="top:270px;font-size:124px">Every change<br>needs a second<br><span style="color:var(--redd)">pair of eyes.</span></div>
  <div class="panel" id="p1" style="left:1240px;top:200px;width:560px;height:680px">
    <div class="ln" style="left:48px;top:56px;width:300px"></div><div class="ln" style="left:48px;top:112px;width:440px"></div>
    <div class="ln" style="left:48px;top:168px;width:360px"></div><div class="ln" style="left:48px;top:224px;width:410px"></div>
    <div class="ln" style="left:48px;top:280px;width:260px"></div><div class="ln" style="left:48px;top:336px;width:430px"></div>
    <div class="ln" style="left:48px;top:392px;width:330px"></div><div class="ln" style="left:48px;top:448px;width:400px"></div>
    <div class="ln" style="left:48px;top:504px;width:280px"></div><div class="ln" style="left:48px;top:560px;width:380px"></div>
  </div>
  <div class="tag" style="color:var(--mutedd)">Illustration</div>
</div>

<div id="s2" class="scene pp clip" data-start="4.2" data-duration="5.8" data-track-index="2">
  <div class="panel" style="left:140px;top:150px;width:1000px;height:760px;background:var(--dark)">
    <div class="ln" style="left:48px;top:48px;width:620px"></div><div class="ln" style="left:48px;top:100px;width:820px"></div>
    <div class="ln" style="left:48px;top:152px;width:540px"></div><div class="ln" style="left:48px;top:204px;width:760px"></div>
    <div class="hit" id="hit" style="left:24px;top:262px;width:952px"><span>line 5</span></div>
    <div class="bubble" id="bub" style="left:150px;top:396px;width:780px">This can crash when the list is empty.</div>
    <div class="ln" style="left:48px;top:600px;width:700px"></div><div class="ln" style="left:48px;top:652px;width:560px"></div>
  </div>
  <div class="big" id="w1" style="left:1200px;top:330px;font-size:104px">Reads<br>the change.</div>
  <div class="big" id="w2" style="left:1200px;top:330px;font-size:104px;color:var(--red)">Flags<br>the line.</div>
  <div class="tag" style="color:var(--mutedl)">Illustration</div>
</div>

<div id="s3" class="scene dk clip" data-start="9.8" data-duration="4.4" data-track-index="3">
  <div class="big" id="t1" style="top:210px;font-size:150px">Build<br>broke?</div>
  <div class="big" id="t2" style="top:560px;font-size:96px;color:var(--redd)">Explained.</div>
  <div class="big" id="t3" style="top:680px;font-size:96px;color:var(--redd)">Fixed where it can.</div>
  <div class="row" id="rw" style="left:1240px;top:300px;width:560px"><span>build</span><b id="rwm" style="font-weight:900">✕</b></div>
  <div class="tag" style="color:var(--mutedd)">Illustration</div>
</div>

<div id="s4" class="scene pp clip" data-start="14.0" data-duration="3.8" data-track-index="4">
  <div class="big" id="s4a" style="top:170px;font-size:230px">Production</div>
  <div class="big" id="s4b" style="top:420px;font-size:230px">waits for</div>
  <div class="big" id="s4c" style="top:670px;font-size:230px;color:var(--red)">your yes.</div>
</div>

<div id="s5" class="scene dk clip" data-start="17.6" data-duration="5.9" data-track-index="5">
  <svg id="mk" class="abs" style="left:140px;top:160px;width:760px;height:760px" viewBox="0 0 400 400">RINGTICK</svg>
  <svg id="wd" class="abs" style="left:980px;top:350px;width:880px;height:{WH}px" viewBox="0 0 {WW} 160" preserveAspectRatio="xMinYMid meet">WORD</svg>
  <div class="abs" id="tg" style="left:990px;top:{TGT}px;font-size:60px;font-weight:700">A reviewer for every change.</div>
  <div class="abs" id="ur" style="left:990px;top:{URT}px;font-size:48px;font-weight:700;color:var(--redd)">ci.heyeddi.com</div>
</div>

<audio id="music" src="assets/music-bed.wav" data-start="0" data-duration="23.5" data-track-index="9" data-volume="0.2" data-fade-in="1" data-fade-out="2"></audio>
<audio id="v1" src="assets/voice/01.wav" data-start="0.5" data-duration="3.157" data-track-index="10"></audio>
<audio id="v2" src="assets/voice/02.wav" data-start="4.6" data-duration="4.629" data-track-index="10"></audio>
<audio id="v3" src="assets/voice/03.wav" data-start="10.2" data-duration="3.435" data-track-index="10"></audio>
<audio id="v4" src="assets/voice/04.wav" data-start="14.5" data-duration="2.603" data-track-index="10"></audio>
<audio id="v5" src="assets/voice/05.wav" data-start="18.6" data-duration="3.029" data-track-index="10"></audio>
<audio id="x1" src="assets/sfx/pop.mp3" data-start="6.6" data-duration="0.72" data-track-index="11" data-volume="0.5"></audio>
<audio id="x2" src="assets/sfx/pop.mp3" data-start="12.2" data-duration="0.72" data-track-index="11" data-volume="0.5"></audio>
<audio id="x3" src="assets/sfx/click-soft.mp3" data-start="19.0" data-duration="0.366" data-track-index="11" data-volume="0.6"></audio>
<audio id="w1a" src="assets/sfx/whoosh-short.mp3" data-start="4.0" data-duration="0.57" data-track-index="12" data-volume="0.3"></audio>
<audio id="w2a" src="assets/sfx/whoosh-short.mp3" data-start="9.6" data-duration="0.57" data-track-index="12" data-volume="0.3"></audio>
<audio id="w3a" src="assets/sfx/whoosh-short.mp3" data-start="13.8" data-duration="0.57" data-track-index="12" data-volume="0.3"></audio>
<audio id="w4a" src="assets/sfx/whoosh-short.mp3" data-start="17.4" data-duration="0.57" data-track-index="12" data-volume="0.3"></audio>
</div>
<script>
window.__timelines=window.__timelines||{};
const tl=gsap.timeline({paused:true});
const E="power3.out",IO="power3.inOut";
/* S1 */
tl.fromTo("#s1a",{opacity:0,y:30},{opacity:1,y:0,duration:0.5,ease:E},0.3);
tl.fromTo("#p1",{opacity:0,x:60},{opacity:1,x:0,duration:0.5,ease:E},0.6);
tl.to("#s1",{x:-1920,duration:0.55,ease:IO},4.0);
/* S2 */
gsap.set("#w1,#w2",{opacity:0});
tl.fromTo("#s2",{x:1920},{x:0,duration:0.55,ease:IO},4.0);
tl.fromTo("#w1",{opacity:0,y:30},{opacity:1,y:0,duration:0.35,ease:E},4.7).to("#w1",{opacity:0,duration:0.2},6.6);
tl.fromTo("#hit",{opacity:0,scaleX:0.6,transformOrigin:"0 50%"},{opacity:1,scaleX:1,duration:0.4,ease:E},6.2);
tl.fromTo("#w2",{opacity:0,y:30},{opacity:1,y:0,duration:0.35,ease:E},6.7);
tl.fromTo("#bub",{opacity:0,y:20,scale:0.94,transformOrigin:"0 0"},{opacity:1,y:0,scale:1,duration:0.4,ease:E},6.7);
tl.to("#s2",{x:-1920,duration:0.55,ease:IO},9.6);
/* S3 */
gsap.set("#t2,#t3",{opacity:0});
tl.fromTo("#s3",{x:1920},{x:0,duration:0.55,ease:IO},9.6);
tl.fromTo("#t1",{opacity:0,y:30},{opacity:1,y:0,duration:0.4,ease:E},10.2);
tl.fromTo("#rw",{opacity:0,x:60},{opacity:1,x:0,duration:0.4,ease:E},10.4);
tl.fromTo("#t2",{opacity:0,y:24},{opacity:1,y:0,duration:0.4,ease:E},11.5);
tl.fromTo("#t3",{opacity:0,y:24},{opacity:1,y:0,duration:0.4,ease:E},12.3);
tl.to("#rw",{backgroundColor:"#f6f1e9",color:"#111111",duration:0.3},12.3);
tl.set("#rwm",{innerText:"✓"},12.3);
tl.to("#s3",{x:-1920,duration:0.55,ease:IO},13.8);
/* S4 */
tl.fromTo("#s4",{x:1920},{x:0,duration:0.55,ease:IO},13.8);
tl.fromTo("#s4a",{opacity:0,y:40},{opacity:1,y:0,duration:0.4,ease:E},14.4);
tl.fromTo("#s4b",{opacity:0,y:40},{opacity:1,y:0,duration:0.4,ease:E},15.0);
tl.fromTo("#s4c",{opacity:0,y:40},{opacity:1,y:0,duration:0.4,ease:E},15.8);
tl.to("#s4",{x:-1920,duration:0.55,ease:IO},17.4);
/* S5 */
gsap.set("#wd,#tg,#ur",{opacity:0});
tl.fromTo("#s5",{x:1920},{x:0,duration:0.55,ease:IO},17.4);
tl.fromTo("#mkbody",{opacity:0,scale:0.94,transformOrigin:"50% 50%"},{opacity:1,scale:1,duration:0.6,ease:"power2.out"},18.0);
tl.fromTo("#mkbar",{x:-160,opacity:0},{x:0,opacity:1,duration:0.55,ease:"power3.out"},18.5);
tl.fromTo("#wd",{opacity:0,x:40},{opacity:1,x:0,duration:0.5,ease:E},18.6);
tl.fromTo("#tg",{opacity:0,y:24},{opacity:1,y:0,duration:0.5,ease:E},19.8);
tl.fromTo("#ur",{opacity:0,y:24},{opacity:1,y:0,duration:0.45,ease:E},20.8);
window.__timelines["main"]=tl; tl.seek(0);
</script></body></html>'''
wh = int(880 * 160 / WW)
html = (HTML.replace("RINGTICK", ENDMARK).replace("WORD", word).replace("{WW}", str(WW))
        .replace("{WH}", str(wh)).replace("{TGT}", str(350 + wh + 60)).replace("{URT}", str(350 + wh + 170)))
(KIT/"video"/"review-film"/"index.html").write_text(html)
