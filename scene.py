"""Animated cartoon header (tourist, plane, palm trees, sea) as a self-contained HTML snippet."""


def _palm(x, y, scale=1.0, flip=False, delay=0.0):
    leaves = ""
    for ang, col in [(-165, "#8FD1A0"), (-125, "#A8DDB2"), (-85, "#8FD1A0"), (-45, "#A8DDB2"), (-5, "#8FD1A0"), (35, "#A8DDB2")]:
        leaves += (f'<path d="M0,0 Q26,-30 66,-8 Q36,-14 0,0Z" fill="{col}" transform="rotate({ang})"/>')
    sx = -scale if flip else scale
    return f"""
<g transform="translate({x},{y}) scale({sx},{scale})">
  <g class="sway" style="animation-delay:{delay}s">
    <path d="M0,0 Q10,-45 -4,-98" stroke="#D2A96A" stroke-width="9" stroke-linecap="round" fill="none"/>
    <g transform="translate(-4,-98)">{leaves}
      <circle cx="-3" cy="6" r="5" fill="#B98B52"/><circle cx="5" cy="7" r="5" fill="#A87A45"/>
    </g>
  </g>
</g>"""


def _tourist():
    skin = "#F4CBA4"
    return f"""
<g transform="translate(720,206)">
 <g class="walk"><g class="flip"><g class="bob">
  <ellipse cx="0" cy="13" rx="14" ry="3" fill="#000" opacity=".08"/>
  <g class="leg a"><rect x="-6" y="-8" width="5.5" height="19" rx="2.7" fill="{skin}"/><rect x="-7" y="8" width="9" height="4.5" rx="2" fill="#2B4257"/></g>
  <g class="leg b"><rect x="1" y="-8" width="5.5" height="19" rx="2.7" fill="{skin}"/><rect x="0" y="8" width="9" height="4.5" rx="2" fill="#2B4257"/></g>
  <rect x="-9" y="-19" width="18" height="12" rx="3" fill="#F2CD5C"/>
  <rect x="-9" y="-43" width="18" height="26" rx="6" fill="#7FB8E0"/>
  <circle cx="-3" cy="-34" r="1.8" fill="#FFF1B5"/><circle cx="4" cy="-28" r="1.8" fill="#FFF1B5"/><circle cx="-2" cy="-24" r="1.6" fill="#FFF1B5"/><circle cx="5" cy="-38" r="1.6" fill="#FFF1B5"/>
  <g class="arm a"><rect x="-3" y="-42" width="5" height="17" rx="2.5" fill="{skin}"/></g>
  <g class="arm b"><rect x="-2" y="-42" width="5" height="17" rx="2.5" fill="{skin}"/>
     <g transform="translate(1,-24)"><rect x="-1" y="-1" width="2" height="4" fill="#B98B52"/><rect x="-7" y="3" width="14" height="11" rx="2" fill="#F2CD5C"/><rect x="-7" y="7" width="14" height="2.5" fill="#7FB8E0"/></g></g>
  <circle cx="0" cy="-53" r="10" fill="{skin}"/>
  <rect x="-1" y="-45" width="3" height="4" fill="{skin}"/>
  <ellipse cx="2" cy="-61" rx="19" ry="4.2" fill="#F7D56B"/>
  <path d="M-10,-61 Q-9,-74 3,-74 Q15,-74 14,-61Z" fill="#F7D56B"/>
  <rect x="-10" y="-65" width="24" height="4" fill="#7FB8E0"/>
  <rect x="-2" y="-55" width="7" height="4.5" rx="2" fill="#2B4257"/><rect x="5.5" y="-55" width="6" height="4.5" rx="2" fill="#2B4257"/>
  <path d="M-3,-54.5 L-9,-56" stroke="#2B4257" stroke-width="1.2"/>
  <path d="M3,-47.5 Q6.5,-45 9,-48" stroke="#B5655A" stroke-width="1.4" fill="none" stroke-linecap="round"/>
 </g></g></g>
</g>"""


def scene_html(title, subtitle, title_size=54):
    WAVE = "M-100,166 q10,-8 20,0 " + "t20,0 " * 80
    return f"""<!doctype html><html><head><meta charset="utf-8">
<style>
@import url('https://fonts.googleapis.com/css2?family=Nunito:wght@700;900&display=swap');
html,body{{margin:0;background:transparent}}
.wrap{{border-radius:22px;overflow:hidden;background:#CFE8F7;line-height:0}}
svg{{width:100%;height:auto;display:block}}
text{{font-family:'Nunito','Trebuchet MS',Arial,sans-serif}}
.plane{{animation:fly 24s linear infinite}}
@keyframes fly{{from{{transform:translate(-260px,0)}}to{{transform:translate(1320px,0)}}}}
.plane .inner{{animation:float 3s ease-in-out infinite alternate}}
@keyframes float{{from{{transform:translateY(-3px)}}to{{transform:translateY(4px)}}}}
.cloud{{animation:drift 16s ease-in-out infinite alternate}}
.cloud.c2{{animation-duration:22s;animation-direction:alternate-reverse}}
@keyframes drift{{from{{transform:translateX(-30px)}}to{{transform:translateX(40px)}}}}
.waves{{animation:wave 4s linear infinite}}
.waves.w2{{animation-duration:6s;animation-direction:reverse}}
@keyframes wave{{from{{transform:translateX(0)}}to{{transform:translateX(-80px)}}}}
.sway{{transform-box:fill-box;transform-origin:50% 100%;animation:sway 4s ease-in-out infinite alternate}}
@keyframes sway{{from{{transform:rotate(-2.5deg)}}to{{transform:rotate(2.5deg)}}}}
.rays{{transform-box:fill-box;transform-origin:center;animation:spin 40s linear infinite}}
@keyframes spin{{to{{transform:rotate(360deg)}}}}
.walk{{animation:walk 16s linear infinite}}
@keyframes walk{{0%{{transform:translateX(-120px)}}48%{{transform:translateX(150px)}}50%{{transform:translateX(150px)}}98%{{transform:translateX(-120px)}}100%{{transform:translateX(-120px)}}}}
.flip{{transform-box:view-box;transform-origin:0 0;animation:flip 16s steps(1,end) infinite}}
@keyframes flip{{0%{{transform:scaleX(1)}}50%{{transform:scaleX(-1)}}100%{{transform:scaleX(1)}}}}
.bob{{animation:bob .5s ease-in-out infinite alternate}}
@keyframes bob{{from{{transform:translateY(0)}}to{{transform:translateY(-1.8px)}}}}
.leg,.arm{{transform-box:fill-box;transform-origin:50% 0%;animation:swing .5s ease-in-out infinite alternate}}
.leg.a,.arm.b{{animation-name:swingA}} .leg.b,.arm.a{{animation-name:swingB}}
@keyframes swingA{{from{{transform:rotate(-28deg)}}to{{transform:rotate(28deg)}}}}
@keyframes swingB{{from{{transform:rotate(28deg)}}to{{transform:rotate(-28deg)}}}}
</style></head><body><div class="wrap">
<svg viewBox="0 0 1200 240" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Cartoon beach scene">
  <rect width="1200" height="240" fill="#CFE8F7"/>
  <g transform="translate(1110,58)"><g class="rays" stroke="#FFE08A" stroke-width="4" stroke-linecap="round">
    <line x1="0" y1="-44" x2="0" y2="-34"/><line x1="0" y1="34" x2="0" y2="44"/><line x1="-44" y1="0" x2="-34" y2="0"/><line x1="34" y1="0" x2="44" y2="0"/>
    <line x1="-31" y1="-31" x2="-24" y2="-24"/><line x1="24" y1="24" x2="31" y2="31"/><line x1="-31" y1="31" x2="-24" y2="24"/><line x1="24" y1="-24" x2="31" y2="-31"/></g>
    <circle r="27" fill="#FFE08A"/></g>
  <g class="cloud"><g fill="#FFFFFF"><ellipse cx="470" cy="62" rx="38" ry="14"/><ellipse cx="496" cy="52" rx="26" ry="15"/><ellipse cx="445" cy="55" rx="22" ry="12"/></g></g>
  <g class="cloud c2"><g fill="#FFFFFF"><ellipse cx="820" cy="105" rx="42" ry="14"/><ellipse cx="848" cy="94" rx="26" ry="14"/><ellipse cx="796" cy="97" rx="22" ry="11"/></g></g>
  <g class="cloud"><g fill="#FFFFFF" opacity=".8"><ellipse cx="1000" cy="40" rx="30" ry="10"/><ellipse cx="1020" cy="32" rx="18" ry="10"/></g></g>

  <g class="plane"><g transform="translate(0,34)"><g class="inner">
    <rect x="-175" y="-9" width="104" height="18" rx="4" fill="#FFF1B5"/>
    <text x="-123" y="4" font-size="11" font-weight="900" text-anchor="middle" fill="#2B4257">Let's go!</text>
    <path d="M-71,0 L-57,-3" stroke="#2B4257" stroke-width="1.4"/>
    <path d="M-52,-5 L-66,-24 L-52,-24 L-30,-8Z" fill="#F2CD5C"/>
    <path d="M-52,-9 Q-52,-14 -36,-14 L26,-14 Q50,-10 50,0 Q50,9 26,9 L-34,9 Q-52,9 -52,-9Z" fill="#FFFFFF"/>
    <path d="M30,-13 Q47,-9 49,-1 L30,-1Z" fill="#9CCBEA"/>
    <rect x="-52" y="-3" width="86" height="4" fill="#7FB8E0"/>
    <path d="M-6,3 L-26,30 L-10,30 L22,3Z" fill="#7FB8E0"/>
    <g fill="#9CCBEA"><circle cx="-34" cy="-8" r="2.8"/><circle cx="-24" cy="-8" r="2.8"/><circle cx="-14" cy="-8" r="2.8"/><circle cx="-4" cy="-8" r="2.8"/><circle cx="6" cy="-8" r="2.8"/></g>
  </g></g></g>

  <rect y="150" width="1200" height="44" fill="#9CCBEA"/>
  <rect y="150" width="1200" height="8" fill="#B9DDF1"/>
  <g class="waves" fill="none" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round" opacity=".85">
    <path d="{WAVE}"/></g>
  <g class="waves w2" fill="none" stroke="#FFFFFF" stroke-width="2.4" stroke-linecap="round" opacity=".6" transform="translate(0,12)">
    <path d="{WAVE}"/></g>
  <path d="M0,192 Q300,180 600,190 T1200,188 L1200,240 L0,240Z" fill="#F8E3A0"/>
  <path d="M0,214 Q300,206 600,214 T1200,210 L1200,240 L0,240Z" fill="#F2D888" opacity=".7"/>

  {_palm(610, 205, 1.0, False, 0)}
  {_palm(1040, 208, 1.15, True, 1.2)}
  {_palm(1150, 212, .8, False, .6)}
  <g transform="translate(548,222)"><rect x="-1.5" y="-44" width="3" height="46" fill="#B98B52"/><path d="M-32,-42 Q0,-72 32,-42Z" fill="#F7D56B"/><path d="M-11,-42 Q-6,-64 0,-67 Q6,-64 11,-42Z" fill="#7FB8E0"/><ellipse cx="0" cy="3" rx="24" ry="4" fill="#F2D888"/></g>
  {_tourist()}

  <text x="40" y="104" font-size="{title_size}" font-weight="900" fill="#2B4257">{title}</text>
  <text x="42" y="140" font-size="21" font-weight="700" fill="#3F6482">{subtitle}</text>
</svg></div></body></html>"""
