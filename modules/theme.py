"""Neythal look: two palettes, CSS transitions, animated shoreline header."""
import html
import streamlit as st

PALETTES = {
    "light": dict(bg="#EEF5F6", surface="#FFFFFF", ink="#0A2530", muted="#47636D",
                  line="#C3D8DD", accent="#0B6E7F", pearl="#8A6314",
                  hero_a="#0A3D4A", hero_b="#0E7C8C",
                  sea_top="#CFF3F6", sea_mid="#6CCBD8", sea_bot="#1B8CA0", ray="255,255,255",
                  glass="rgba(255,255,255,.84)", glass2="rgba(255,255,255,.92)", sand="#E8D7A3",
                  glow="rgba(11,110,127,.45)", lightO="1", darkO="0"),
    "dark": dict(bg="#06141B", surface="#0D2631", ink="#E6F1F3", muted="#9DB8C0",
                 line="#1E4150", accent="#4FD1C5", pearl="#E3C77D",
                 hero_a="#04222B", hero_b="#0B4F58",
                 sea_top="#0D4A5A", sea_mid="#062833", sea_bot="#01080C", ray="110,235,220",
                 glass="rgba(5,19,26,.80)", glass2="rgba(8,28,38,.92)", sand="#1A2B2D",
                 glow="rgba(79,209,197,.55)", lightO="0", darkO="1"),
}

FONTS = ("@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@500;700"
         "&family=Instrument+Sans:wght@400;600&family=Noto+Sans+Tamil:wght@500&display=swap');")

CSS = """
.stApp{background:var(--bg)!important;color:var(--ink);font-family:'Instrument Sans',system-ui,sans-serif;
  transition:background-color .6s ease,color .6s ease}
[data-testid=stHeader]{background:transparent!important}
.stApp h1,.stApp h2,.stApp h3,.stApp h4{font-family:'Bricolage Grotesque',system-ui,sans-serif;color:var(--ink);letter-spacing:-.01em}
.stApp p,.stApp li,.stApp label,.stApp .stMarkdown{color:var(--ink)}
[data-testid=stCaptionContainer],[data-testid=stCaptionContainer] *{color:var(--muted)!important}
[data-testid=stSidebar]{background:var(--surface)!important;border-right:1px solid var(--line);transition:background-color .6s ease}
[data-testid=stSidebar] *{color:var(--ink)}
.block-container{padding-top:2rem;max-width:1180px}
/* page change: remount (new container key) replays this */
[class*="st-key-page_"]{animation:tideIn .55s cubic-bezier(.2,.7,.2,1) both}
@keyframes tideIn{from{opacity:0;transform:translateY(16px);filter:blur(3px)}to{opacity:1;transform:none;filter:none}}
/* header */
.hero{position:relative;overflow:hidden;border-radius:18px;padding:2rem 2rem 3.4rem;color:#fff;
  background:linear-gradient(135deg,var(--hero_a),var(--hero_b));margin-bottom:1.4rem;transition:background .6s ease}
.hero h1,.hero p,.hero span{color:#fff!important;margin:0}
.hero h1{font-size:2.6rem;line-height:1.1}
.hero.page h1{font-size:1.9rem}
.hero .ta{font-family:'Noto Sans Tamil',sans-serif;font-size:1.3rem;opacity:.85;margin-left:.6rem}
.hero p{max-width:60ch;margin-top:.5rem;opacity:.92}
.wave{position:absolute;left:0;bottom:0;width:200%;height:46px;animation:drift 16s linear infinite}
.wave.b{height:34px;animation-duration:10s;animation-direction:reverse}
@keyframes drift{to{transform:translateX(-50%)}}
/* tiles */
[class*="st-key-tile_"]{background:var(--surface);border:1px solid var(--line);border-radius:16px;padding:1rem;
  transition:transform .25s ease,border-color .25s ease,background-color .6s ease,box-shadow .25s ease}
[class*="st-key-tile_"]:hover{transform:translateY(-4px);border-color:var(--accent);box-shadow:0 10px 24px -14px var(--accent)}
.tile-t{font-family:'Bricolage Grotesque',sans-serif;font-weight:700;font-size:1.1rem}
.tile-d{color:var(--muted)!important;font-size:.92rem;min-height:2.6em}
.stButton>button,.stDownloadButton>button{border-radius:999px;border:1.5px solid var(--accent);background:transparent;
  color:var(--accent);font-weight:600;transition:all .2s ease}
.stButton>button p,.stDownloadButton>button p{color:inherit!important}
.stButton>button:hover,.stDownloadButton>button:hover{background:var(--accent);color:var(--bg)!important;border-color:var(--accent)}
.stButton>button:focus-visible,input:focus-visible{outline:3px solid var(--pearl)!important;outline-offset:2px}
[data-testid=stMetric]{background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:.8rem 1rem;
  transition:background-color .6s ease}
[data-testid=stMetric] *{color:var(--ink)!important}
[data-testid=stMetricLabel] *{color:var(--muted)!important}
[data-baseweb=select]>div,[data-baseweb=input]>div,[data-baseweb=base-input],textarea,input{
  background:var(--surface)!important;color:var(--ink)!important;border-color:var(--line)!important}
[data-baseweb=popover] ul,[data-baseweb=popover] li,[role=listbox]{background:var(--surface)!important;color:var(--ink)!important}
[data-testid=stNumberInput] button{background:var(--surface)!important;color:var(--ink)!important}
[data-baseweb=tab-highlight]{background:var(--accent)!important}
[data-baseweb=tab] p{color:var(--ink)}
[data-testid=stAlert]{background:var(--surface)!important;border:1px solid var(--line);border-radius:12px}
[data-testid=stAlert] *{color:var(--ink)!important}
[data-testid=stExpander]{background:var(--surface);border:1px solid var(--line)!important;border-radius:12px}
[data-testid=stExpander] *{color:var(--ink)}
.chip{display:inline-block;padding:.15rem .7rem;border-radius:999px;font-size:.85rem;font-weight:600;
  border:1.5px solid var(--accent);color:var(--accent);margin:0 .4rem .6rem 0}
.chip.demo{border-color:var(--pearl);color:var(--pearl)}
.foot{color:var(--muted);font-size:.85rem;margin-top:2.5rem;border-top:1px solid var(--line);padding-top:.8rem}
[data-testid=stTable] table,[data-testid=stTable] th,[data-testid=stTable] td{color:var(--ink)!important;
  background:var(--surface)!important;border-color:var(--line)!important}
[data-baseweb=select] *,[data-baseweb=radio] *,[data-testid=stWidgetLabel] *,[data-testid=stCheckbox] *,
[data-testid=stToggle] *,[data-testid=stSlider] *,[data-baseweb=tab-list] button *,
[data-testid=stExpander] summary *,[data-testid=stToolbar] *,[data-testid=stHeader] *{color:var(--ink)!important}
[data-baseweb=tag],[data-baseweb=tag] *{background:var(--accent)!important;color:var(--bg)!important}
::placeholder{color:var(--muted)!important;opacity:1}
[data-baseweb=popover] li:hover,[data-baseweb=popover] [role=option]:hover{background:var(--line)!important}
[data-testid=stPlotlyChart]{border:1px solid var(--line);border-radius:14px;overflow:hidden;
  background:var(--surface);transition:background-color .6s ease}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
"""

OCEAN_CSS = r'''
/* ================= OCEAN WORLD ================= */
.ocean-scene{position:fixed;inset:0;z-index:0;pointer-events:none;overflow:hidden}
.ocean-scene *{pointer-events:none}
[data-testid=stElementContainer]:has(.ocean-scene){position:absolute;height:0;margin:0;overflow:visible}
[data-testid=stAppViewContainer]{position:relative;z-index:1}
.sea{position:absolute;inset:0;transition:opacity .9s ease}
.sea.l{background:linear-gradient(180deg,var(--sea_top) 0%,var(--sea_mid) 52%,var(--sea_bot) 100%);opacity:var(--lightO)}
.sea.d{background:radial-gradient(120% 70% at 50% 0%,var(--sea_top) 0%,var(--sea_mid) 45%,var(--sea_bot) 100%);opacity:var(--darkO)}
.caustics{position:absolute;inset:-20% 0 30% 0;opacity:.35;mix-blend-mode:soft-light;
  background:
   radial-gradient(40px 18px at 20% 30%,rgba(255,255,255,.9),transparent 70%),
   radial-gradient(60px 24px at 55% 60%,rgba(255,255,255,.8),transparent 70%),
   radial-gradient(48px 20px at 80% 25%,rgba(255,255,255,.9),transparent 70%),
   radial-gradient(70px 26px at 38% 80%,rgba(255,255,255,.7),transparent 70%);
  background-size:380px 220px;animation:caustic 18s linear infinite}
@keyframes caustic{to{background-position:380px 220px}}
.ray{position:absolute;top:-10%;height:120%;transform-origin:50% 0;
  background:linear-gradient(180deg,rgba(var(--ray),.34),rgba(var(--ray),.08) 55%,transparent 85%);
  filter:blur(6px);animation:ray 11s ease-in-out infinite alternate}
@keyframes ray{from{opacity:.25;transform:skewX(-20deg) translateX(-30px)}to{opacity:.85;transform:skewX(-14deg) translateX(40px)}}
.bub{position:absolute;bottom:-40px;left:var(--l);width:var(--s);height:var(--s);border-radius:50%;
  background:radial-gradient(circle at 32% 30%,rgba(255,255,255,.95),rgba(255,255,255,.18) 55%,rgba(255,255,255,.06));
  border:1px solid rgba(255,255,255,.45);animation:rise var(--d) linear var(--dl) infinite}
@keyframes rise{0%{transform:translate(0,0);opacity:0}8%{opacity:1}33%{transform:translate(14px,-36vh)}
  66%{transform:translate(-12px,-74vh)}100%{transform:translate(8px,-116vh);opacity:.2}}
.plankton{position:absolute;inset:0;opacity:var(--darkO);transition:opacity .9s ease}
.dot{position:absolute;left:var(--l);top:var(--t);width:var(--s);height:var(--s);border-radius:50%;
  background:rgba(var(--ray),.95);box-shadow:0 0 10px 3px rgba(var(--ray),.55);
  animation:plank var(--d) ease-in-out var(--dl) infinite alternate}
@keyframes plank{from{transform:translate(0,0);opacity:.15}to{transform:translate(30px,-40px);opacity:1}}
.fish{position:absolute;left:0;top:var(--t);width:var(--w);will-change:transform;
  animation:var(--dir) var(--d) linear var(--dl) infinite;opacity:var(--o,1);filter:blur(var(--b,0px))}
.fish .bob{animation:bob 3.4s ease-in-out infinite alternate}
.fish.r svg{transform:scaleX(-1)}
.fish svg{display:block;width:100%;height:auto;overflow:visible;filter:drop-shadow(0 6px 8px rgba(0,30,40,.28))}
.fish .tail{transform-box:fill-box;transform-origin:0% 50%;animation:wag .55s ease-in-out infinite alternate}
@keyframes swimR{from{transform:translateX(-25vw)}to{transform:translateX(112vw)}}
@keyframes swimL{from{transform:translateX(112vw)}to{transform:translateX(-25vw)}}
@keyframes bob{from{transform:translateY(-12px)}to{transform:translateY(14px)}}
@keyframes wag{from{transform:rotate(-14deg)}to{transform:rotate(14deg)}}
.jelly{position:absolute;left:var(--l);top:var(--t);width:var(--w);animation:jdrift var(--d) ease-in-out var(--dl) infinite alternate;
  filter:drop-shadow(0 0 14px rgba(255,150,220,.65))}
.jelly svg{display:block;width:100%;overflow:visible;animation:jpulse 2.6s ease-in-out infinite;transform-origin:50% 20%}
.jelly .tent{transform-box:fill-box;transform-origin:50% 0;animation:tent 2.2s ease-in-out infinite alternate}
@keyframes jdrift{from{transform:translate(0,40px)}to{transform:translate(40px,-90px)}}
@keyframes jpulse{0%,100%{transform:scale(1,1)}50%{transform:scale(1.08,.9)}}
@keyframes tent{from{transform:rotate(-7deg) scaleY(1)}to{transform:rotate(7deg) scaleY(.92)}}
.turtle .flip{transform-box:fill-box;transform-origin:15% 10%;animation:flap 1.8s ease-in-out infinite alternate}
@keyframes flap{from{transform:rotate(-16deg)}to{transform:rotate(18deg)}}
.floor{position:absolute;left:0;right:0;bottom:0;width:100%;height:clamp(150px,24vh,240px);display:block}
.sand{fill:var(--sand)}
.kelp{transform-box:fill-box;transform-origin:50% 100%;animation:sway var(--d,6s) ease-in-out var(--dl,0s) infinite alternate}
@keyframes sway{from{transform:rotate(-6deg) skewX(-3deg)}to{transform:rotate(7deg) skewX(3deg)}}
.glint{animation:glint 3.2s ease-in-out var(--dl,0s) infinite}
@keyframes glint{0%,70%,100%{opacity:.25}85%{opacity:1}}
.lid{transform-box:fill-box;transform-origin:0% 100%;animation:lid 5s ease-in-out infinite alternate}
@keyframes lid{from{transform:rotate(-6deg)}to{transform:rotate(-26deg)}}
/* ---- glass world UI ---- */
.block-container{position:relative;background:none!important;margin-top:1.2rem;margin-bottom:3rem;padding:2rem 2.2rem 2.4rem}
.block-container::before{content:"";position:absolute;inset:0;z-index:1;pointer-events:none;border-radius:26px;
  background:var(--glass);backdrop-filter:blur(14px) saturate(1.25);-webkit-backdrop-filter:blur(14px) saturate(1.25);
  border:1px solid var(--line);box-shadow:0 24px 70px -30px rgba(0,25,35,.55),inset 0 1px 0 rgba(255,255,255,.18);
  transition:background-color .7s ease,border-color .7s ease}
.block-container>[data-testid=stVerticalBlock]>*{position:relative;z-index:2}
.block-container>[data-testid=stVerticalBlock]>[data-testid=stElementContainer]:has(.ocean-scene){position:absolute;z-index:0;height:0;margin:0}
[data-testid=stSidebar]{background:var(--glass)!important;backdrop-filter:blur(16px);-webkit-backdrop-filter:blur(16px);transition:background-color .7s ease}
.stApp h3::after{content:"";display:block;width:54px;height:4px;margin-top:.35rem;border-radius:4px;
  background:linear-gradient(90deg,var(--accent),var(--pearl));animation:grow .8s ease both}
@keyframes grow{from{width:0}to{width:54px}}
[class*="st-key-tile_"],[data-testid=stMetric]{
  background:linear-gradient(var(--glass2),var(--glass2)) padding-box,linear-gradient(135deg,var(--accent),var(--pearl) 55%,var(--accent)) border-box!important;
  border:1.5px solid transparent!important;border-radius:18px;
  box-shadow:0 10px 26px -18px var(--glow);animation:popIn .65s cubic-bezier(.2,.7,.2,1) both}
[data-testid=stMetric]:hover{box-shadow:0 0 0 2px var(--glow),0 14px 30px -14px var(--glow);transform:translateY(-2px);transition:all .25s ease}
[data-testid=stMetricValue]{font-family:'Bricolage Grotesque',system-ui,sans-serif;font-weight:700;text-shadow:0 0 18px var(--glow)}
[data-testid=stColumn]:nth-child(2) [data-testid=stMetric],[data-testid=stColumn]:nth-child(2) [class*="st-key-tile_"]{animation-delay:.08s}
[data-testid=stColumn]:nth-child(3) [data-testid=stMetric],[data-testid=stColumn]:nth-child(3) [class*="st-key-tile_"]{animation-delay:.16s}
[data-testid=stColumn]:nth-child(4) [data-testid=stMetric]{animation-delay:.24s}
@keyframes popIn{from{opacity:0;transform:translateY(18px) scale(.97)}to{opacity:1;transform:none}}
[class*="st-key-tile_active_"]{box-shadow:0 0 0 2px var(--accent),0 0 28px -4px var(--glow)!important}
.stButton>button{background:linear-gradient(180deg,rgba(255,255,255,.14),transparent);box-shadow:0 0 0 0 var(--glow)}
.stButton>button:hover,.stDownloadButton>button:hover{box-shadow:0 0 22px 2px var(--glow);transform:translateY(-1px)}
.stButton>button:active{transform:translateY(1px) scale(.98)}
.stButton>button:disabled{opacity:1!important;border-color:var(--pearl)!important;color:var(--pearl)!important;animation:pearl 2.6s ease-in-out infinite}
.stButton>button:disabled p{color:var(--pearl)!important}
@keyframes pearl{0%,100%{box-shadow:0 0 0 0 transparent}50%{box-shadow:0 0 18px 1px var(--pearl)}}
.chip{background:var(--glass2);box-shadow:0 0 14px -4px var(--glow)}
[class*="st-key-page_"]{position:relative}
[class*="st-key-page_"]::before{content:"";position:absolute;inset:0;pointer-events:none;z-index:3;border-radius:20px;
  background:
   radial-gradient(circle at 14% 105%,rgba(255,255,255,.7) 0 7px,transparent 8px),
   radial-gradient(circle at 30% 110%,rgba(255,255,255,.55) 0 11px,transparent 12px),
   radial-gradient(circle at 52% 108%,rgba(255,255,255,.65) 0 6px,transparent 7px),
   radial-gradient(circle at 73% 112%,rgba(255,255,255,.55) 0 13px,transparent 14px),
   radial-gradient(circle at 90% 106%,rgba(255,255,255,.7) 0 8px,transparent 9px);
  animation:burst 1.3s ease-out both}
@keyframes burst{from{transform:translateY(0);opacity:1}to{transform:translateY(-120%);opacity:0}}
.hero{box-shadow:0 20px 50px -24px var(--glow),inset 0 1px 0 rgba(255,255,255,.25)}
.hero h1{text-shadow:0 0 28px rgba(150,255,245,.55),0 2px 0 rgba(0,0,0,.18)}
.hero .hb{position:absolute;bottom:-20px;left:var(--l);width:var(--s);height:var(--s);border-radius:50%;
  background:radial-gradient(circle at 30% 30%,rgba(255,255,255,.9),rgba(255,255,255,.12));border:1px solid rgba(255,255,255,.4);
  animation:hrise var(--d) linear var(--dl) infinite}
@keyframes hrise{from{transform:translateY(0);opacity:0}15%{opacity:1}to{transform:translateY(-260px);opacity:0}}
.hero .fish{--b:0px;z-index:1;top:var(--t)}
.hero h1,.hero p{position:relative;z-index:2}
*::-webkit-scrollbar{width:10px;height:10px}
*::-webkit-scrollbar-thumb{background:var(--accent);border-radius:10px;border:2px solid transparent;background-clip:content-box}
@media (max-width:760px){.fish.far,.jelly.j3,.turtle{display:none}.block-container{padding:1.2rem 1rem}}
'''

import random as _random


def _fish(body, fin, stripe=None):
    bands = (f'<path d="M45 9 C41 22 41 38 45 51" stroke="{stripe}" stroke-width="7" fill="none"/>'
             f'<path d="M66 8 C63 22 63 38 66 52" stroke="{stripe}" stroke-width="4" fill="none" opacity=".85"/>') if stripe else ""
    return ('<svg viewBox="0 0 122 60" aria-hidden="true">'
            f'<path class="tail" fill="{fin}" d="M92 30 L120 8 C112 24 112 36 120 52Z"/>'
            f'<path fill="{fin}" d="M38 13 C48 -3 70 0 78 15Z"/><path fill="{fin}" d="M50 47 C58 59 74 59 78 45Z"/>'
            f'<path fill="{body}" d="M8 30 C22 4 72 2 98 30 C72 58 22 56 8 30Z"/>{bands}'
            '<path fill="rgba(255,255,255,.30)" d="M20 28 C34 12 62 10 86 26 C62 20 38 22 20 28Z"/>'
            '<circle cx="26" cy="27" r="4.4" fill="#fff"/><circle cx="25" cy="27" r="2.3" fill="#06202A"/></svg>')


def _swimmer(svg, top, w, dur, delay, right, opacity=1, blur=0, cls=""):
    d = "swimR" if right else "swimL"
    flip = " r" if right else ""
    return (f'<div class="fish{flip} {cls}" style="--t:{top}%;--w:{w}px;--d:{dur}s;--dl:{delay}s;--dir:{d};--o:{opacity};--b:{blur}px">'
            f'<div class="bob">{svg}</div></div>')


def _jelly(l, t, w, d, dl, color, cls):
    tents = "".join(f'<path class="tent" style="animation-delay:{i*.25}s" d="M{x} 40 C{x-5} 58 {x+6} 70 {x-1} 96" '
                    f'stroke="{color}" stroke-width="2.6" fill="none" stroke-linecap="round" opacity=".75"/>'
                    for i, x in enumerate((12, 21, 30, 39, 48)))
    return (f'<div class="jelly {cls}" style="--l:{l}%;--t:{t}%;--w:{w}px;--d:{d}s;--dl:{dl}s">'
            f'<svg viewBox="0 0 60 100" aria-hidden="true"><path d="M3 40 C3 -4 57 -4 57 40 C49 35 41 42 30 37 C19 42 11 35 3 40Z" fill="{color}" opacity=".62"/>'
            '<path d="M12 28 C14 12 28 6 40 10" stroke="#fff" stroke-width="3" fill="none" opacity=".55" stroke-linecap="round"/>'
            f'{tents}</svg></div>')


TURTLE = ('<div class="fish turtle" style="--t:68%;--w:210px;--d:110s;--dl:-35s;--dir:swimR;--o:.95">'
          '<div class="bob"><svg viewBox="0 0 150 86" aria-hidden="true">'
          '<path class="flip" fill="#5BBF86" d="M40 50 C34 64 22 70 12 68 C26 60 30 54 34 46Z"/>'
          '<path fill="#C9E8A0" d="M28 48 L112 48 C104 60 38 60 28 48Z"/>'
          '<path fill="#2F8F5F" d="M28 48 C28 12 104 10 114 48Z"/>'
          '<path d="M44 46 C48 26 62 20 70 20 M70 20 C84 22 98 32 100 46 M70 20 L70 46 M52 34 L88 34" stroke="#8FE0B0" stroke-width="2.4" fill="none" opacity=".8"/>'
          '<ellipse cx="128" cy="44" rx="15" ry="10" fill="#5BBF86"/><circle cx="134" cy="41" r="2.6" fill="#06202A"/>'
          '<path class="flip" fill="#5BBF86" d="M92 50 C98 70 118 80 132 76 C116 66 108 58 104 48Z"/></svg></div></div>')

MANTA = ('<div class="fish far" style="--t:11%;--w:340px;--d:150s;--dl:-60s;--dir:swimL;--o:.14;--b:2px">'
         '<div class="bob"><svg viewBox="0 0 200 70" aria-hidden="true"><path fill="#021a22" d="M0 36 C40 0 70 4 100 26 C130 4 160 0 200 36 C160 30 130 38 100 66 C70 38 40 30 0 36Z"/>'
         '<path stroke="#021a22" stroke-width="3" fill="none" d="M100 50 C100 62 104 68 112 72"/></svg></div></div>')


def _coral(x, y, color, kind):
    if kind == "branch":
        d = "M0 0 V-46 M0 -18 L-16 -40 M0 -30 L18 -52 M-16 -40 L-24 -54 M18 -52 L26 -64 M0 -46 L-4 -64"
        return (f'<g transform="translate({x},{y})"><path class="kelp" style="--d:7s;--dl:{x%5}s" d="{d}" stroke="{color}" stroke-width="8" '
                'fill="none" stroke-linecap="round"/></g>')
    if kind == "fan":
        return (f'<g transform="translate({x},{y})"><path class="kelp" style="--d:8s" d="M0 0 L-34 -50 C-12 -72 12 -72 34 -50Z" fill="{color}" opacity=".9"/>'
                '<path d="M0 0 L-18 -56 M0 0 L0 -64 M0 0 L18 -56" stroke="rgba(255,255,255,.35)" stroke-width="2" fill="none"/></g>')
    return (f'<g transform="translate({x},{y})"><path d="M-30 0 C-30 -44 30 -44 30 0Z" fill="{color}"/>'
            '<path d="M-20 -8 C-14 -26 -4 -30 0 -34 M2 -34 C8 -28 14 -22 18 -8 M-8 -6 C-6 -18 4 -22 6 -6" stroke="rgba(255,255,255,.4)" stroke-width="2.4" fill="none"/></g>')


def _kelp(x, h, color, d, dl):
    return (f'<g transform="translate({x},214)"><path class="kelp" style="--d:{d}s;--dl:{dl}s" fill="{color}" '
            f'd="M0 0 C16 -{h*.3:.0f} -14 -{h*.6:.0f} 8 -{h} C-6 -{h*.62:.0f} 12 -{h*.3:.0f} -9 0Z"/></g>')


def _shell(x, y, s=1):
    return (f'<g transform="translate({x},{y}) scale({s})"><path d="M0 0 C10 20 70 20 80 0Z" fill="#CBB5E2"/>'
            '<path d="M8 4 C20 14 60 14 72 4" stroke="#fff" stroke-width="1.6" fill="none" opacity=".6"/>'
            '<circle cx="40" cy="-3" r="10" fill="url(#pearlg)"/><ellipse class="glint" cx="36" cy="-7" rx="3.2" ry="2" fill="#fff"/>'
            '<path class="lid" d="M2 0 C12 -34 68 -34 78 0 C62 -16 18 -16 2 0Z" fill="#E6D4F2"/></g>')


def _floor():
    r = _random.Random(11)
    kelp = "".join(_kelp(x, h, c, d, dl) for x, h, c, d, dl in (
        (40, 170, "#2FA36B", 6, 0), (78, 130, "#1E8A5A", 7, -2), (170, 110, "#37B77A", 5, -1),
        (300, 90, "#27A06A", 6, -3), (700, 80, "#2FA36B", 7, -1), (1010, 120, "#1E8A5A", 6, -2),
        (1290, 160, "#37B77A", 7, 0), (1360, 120, "#27A06A", 5, -3), (1405, 175, "#1E8A5A", 6, -1)))
    corals = "".join((
        _coral(230, 206, "#FF6B9A", "branch"), _coral(380, 212, "#FF9A3C", "fan"), _coral(450, 210, "#B565E0", "dome"),
        _coral(560, 214, "#FF6B9A", "dome"), _coral(900, 212, "#FFB347", "branch"), _coral(980, 210, "#B565E0", "fan"),
        _coral(1130, 208, "#FF6B9A", "branch"), _coral(1210, 214, "#FF9A3C", "dome")))
    stars = ('<g transform="translate(610,208) scale(1.1)"><path fill="#FF8A5B" d="M0 -14 L4 -5 L14 -4 L6 3 L9 13 L0 7 L-9 13 L-6 3 L-14 -4 L-4 -5Z"/></g>'
             '<g transform="translate(1065,214) rotate(20) scale(.9)"><path fill="#FF5C7A" d="M0 -14 L4 -5 L14 -4 L6 3 L9 13 L0 7 L-9 13 L-6 3 L-14 -4 L-4 -5Z"/></g>')
    shells = _shell(660, 204) + _shell(810, 210, .85) + _shell(120, 212, .75) + _shell(1250, 214, .8)
    pearls = "".join(f'<circle cx="{x}" cy="{y}" r="{rr}" fill="url(#pearlg)"/>' for x, y, rr in (
        (520, 218, 5), (545, 222, 4), (760, 220, 6), (960, 223, 4), (1170, 221, 5), (260, 222, 4), (350, 219, 5)))
    return ('<svg class="floor" viewBox="0 0 1440 240" preserveAspectRatio="xMidYMax slice" aria-hidden="true">'
            '<defs><radialGradient id="pearlg" cx="35%" cy="30%" r="75%"><stop offset="0" stop-color="#fff"/>'
            '<stop offset=".45" stop-color="#F5E9FF"/><stop offset="1" stop-color="#B8A5D6"/></radialGradient></defs>'
            f'{kelp}<path class="sand" d="M0 206 C240 180 480 220 720 202 C960 184 1200 222 1440 198 V240 H0Z"/>'
            f'{corals}{stars}{shells}{pearls}</svg>')


def _scene():
    r = _random.Random(7)
    bubbles = "".join(f'<span class="bub" style="--l:{r.randint(2,98)}%;--s:{r.randint(6,26)}px;--d:{r.randint(11,24)}s;--dl:-{r.randint(0,22)}s"></span>'
                      for _ in range(22))
    dots = "".join(f'<span class="dot" style="--l:{r.randint(2,98)}%;--t:{r.randint(8,90)}%;--s:{r.randint(2,4)}px;--d:{r.randint(5,12)}s;--dl:-{r.randint(0,9)}s"></span>'
                   for _ in range(34))
    rays = "".join(f'<div class="ray" style="left:{x}%;width:{w}px"></div>' for x, w in ((6, 130), (24, 90), (47, 170), (68, 100), (86, 140)))
    school = "".join(_swimmer(_fish("#CDEFF6", "#8FD3E3"), 60 + r.randint(-4, 6), 30, 34, -4 - i * 1.1, False, .95) for i in range(7))
    fishes = "".join((
        _swimmer(_fish("#FF7A2F", "#FF9B54", "#fff"), 17, 74, 40, -6, True),
        _swimmer(_fish("#2F6FFF", "#FFD23F"), 33, 96, 54, -22, False),
        _swimmer(_fish("#FFD54A", "#2B2B2B", "#2B2B2B"), 50, 86, 47, -14, True),
        _swimmer(_fish("#FF5C9A", "#FFB3D1"), 74, 64, 45, -31, True),
        _swimmer(_fish("#9B6BFF", "#E3D1FF", "#E3D1FF"), 42, 70, 60, -41, False),
        _swimmer(_fish("#5AA9C9", "#3E7FA3"), 26, 46, 78, -18, True, .5, 1.5, "far"),
        _swimmer(_fish("#4C8FB0", "#356C8C"), 45, 40, 88, -52, False, .45, 2, "far"),
        school))
    jellies = _jelly(8, 38, 62, 17, 0, "#FF9AD5", "j1") + _jelly(88, 28, 54, 21, -6, "#9AE8FF", "j2") + _jelly(70, 52, 46, 24, -11, "#C9A2FF", "j3")
    return ('<div class="ocean-scene" aria-hidden="true"><div class="sea l"></div><div class="sea d"></div>'
            f'<div class="caustics"></div>{rays}<div class="plankton">{dots}</div>{MANTA}{fishes}{TURTLE}{jellies}{bubbles}{_floor()}</div>')


SCENE = _scene()


def _hero_decor():
    r = _random.Random(3)
    bubs = "".join(f'<span class="hb" style="--l:{r.randint(4,96)}%;--s:{r.randint(5,14)}px;--d:{r.randint(5,9)}s;--dl:-{r.randint(0,8)}s"></span>' for _ in range(12))
    fish = (_swimmer(_fish("#FF7A2F", "#FFB27A", "#fff"), 16, 46, 17, -3, True) +
            _swimmer(_fish("#FFD54A", "#FFF0A8"), 46, 34, 13, -9, False))
    return bubs + fish


WAVE = ('<svg class="wave{c}" viewBox="0 0 1200 60" preserveAspectRatio="none" aria-hidden="true">'
        '<path fill="rgba(255,255,255,{a})" d="M0 30 C75 0 225 60 300 30 S525 0 600 30 S825 60 900 30 '
        'S1125 0 1200 30 V60 H0Z"/></svg>')


def inject(mode: str) -> None:
    p = PALETTES[mode]
    variables = ";".join(f"--{k}:{v}" for k, v in p.items())
    st.markdown(f"<style>{FONTS}:root{{{variables}}}{CSS}{OCEAN_CSS}</style>{SCENE}", unsafe_allow_html=True)


def hero(title: str, text: str, tamil: str = "", page: bool = False) -> None:
    ta = f'<span class="ta">{html.escape(tamil)}</span>' if tamil else ""
    st.markdown(
        f'<div class="hero{" page" if page else ""}"><h1>{html.escape(title)}{ta}</h1>'
        f'<p>{html.escape(text)}</p>{_hero_decor()}{WAVE.format(c="", a=".14")}{WAVE.format(c=" b", a=".10")}</div>',
        unsafe_allow_html=True)


def chip(text: str, demo: bool = False) -> None:
    st.markdown(f'<span class="chip{" demo" if demo else ""}">{html.escape(text)}</span>',
                unsafe_allow_html=True)
