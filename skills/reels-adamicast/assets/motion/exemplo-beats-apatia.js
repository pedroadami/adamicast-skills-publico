// Reel de teste · "Depressão não é tristeza, é apatia" (85 s) · pele AdamiCast · mapa em assets/map.md
// Telas = ilustração conceitual declarada (assets/SOURCES.md). Nenhum número, logo ou print inventado.
const A = (p, n = 1, after = 0) => K.at(p, n, after);
const SPLIT_TOP = 240;
const CHEST = 1250;
const TL = K.tl;
const BAD = "#ff8a6a";
// helpers de HTML (vidro escuro, cor no gráfico)
const ico = (n, c = "var(--lav)", s = 44) => `<span style="display:inline-flex;width:${s}px;height:${s}px">${K.icon(n).replace("<svg", `<svg style="width:100%;height:100%;stroke:${c};fill:none;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round"`)}</span>`;
const ROW = (cls, inner, extra = "") => `<div class="${cls}" style="display:flex;align-items:center;gap:22px;padding:20px 26px;border-radius:20px;background:rgba(255,255,255,.06);border:1.5px solid rgba(var(--hiRGB),.22);font:700 40px/1.1 var(--fS);${extra}">${inner}</div>`;
const swap = (full, split, t) => { K.layout(full ? "full" : "split", t); K.hideMouth(t - 0.05, t + 0.5); };

// ---------------------------------------------------------------- 1) GANCHO 0-2,0 s
const tG = A("todo mundo acha") - 0.05;
K.camcorder(0, tG, { label: "MITO · SAÚDE MENTAL" });
K.glitch(tG);
K.punch(tG + 0.1, 1.14);
K.hideMouth(0, A("depressao nao se"));
K.stack([
  { text: "todo mundo acha", t: A("todo mundo acha") + 0.05, style: "blur" },
  { text: "que é tristeza?", t: A("e tristeza"), style: "glow" },
], { top: 1170, size: 78, until: A("depressao nao se") - 0.05 });

// ---------------------------------------------------------------- 2) 4,36 "Depressão não se relaciona com a tristeza" SPLIT: ≠
const t2 = A("depressao nao se") - 0.1;
swap(false, 0, t2);
K.section({ kicker: "O mito", title: "Depressão ≠ tristeza", acc: [0] }, t2 + 0.1, { y: SPLIT_TOP, until: A("depressao e apatia") - 0.15 });
K.panel(`
  <div class="a" style="position:absolute;left:30px;top:110px;width:330px;height:300px;border-radius:24px;background:rgba(255,255,255,.07);border:2px solid rgba(var(--hiRGB),.45);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px;font:800 40px/1 var(--fS)">${ico("eye", "var(--lav)", 84)}Depressão</div>
  <div class="neq" style="position:absolute;left:392px;top:150px;width:116px;text-align:center;font:900 130px/1 var(--fD);color:#ff8a6a;text-shadow:0 0 30px rgba(255,138,106,.6)">≠</div>
  <div class="b" style="position:absolute;left:540px;top:110px;width:330px;height:300px;border-radius:24px;background:rgba(255,255,255,.07);border:2px solid rgba(255,255,255,.2);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px;font:800 40px/1 var(--fS)">${ico("chat", "#fff", 84)}Tristeza</div>
  <div class="foot" style="position:absolute;left:30px;right:30px;bottom:26px;font:600 20px/1 var(--fM);letter-spacing:.1em;color:var(--muted)">ILUSTRAÇÃO CONCEITUAL</div>`, t2 + 0.2, {
  box: { x: 90, y: 400, w: 900, h: 520 },
  steps: [
    { sel: ".a", t: A("depressao nao se"), sfx: false },
    { sel: ".b", t: A("com a tristeza"), sfx: false },
    { sel: ".neq", t: A("nao se relaciona"), sfx: "stamp" },
    { sel: ".foot", t: A("diretamente"), anim: "fade", sfx: false },
  ],
  until: A("depressao e apatia") - 0.15,
});

// ---------------------------------------------------------------- 3) 7,46 "Depressão é apatia, tá?" FULL
const t3 = A("depressao e apatia") - 0.1;
K.leak(t3 - 0.05, 0.5);
swap(true, 0, t3);
K.punch(t3 + 0.5, 1.16);
K.stack([
  { text: "depressão", t: A("depressao e apatia"), style: "blur" },
  { text: "é apatia", t: A("apatia"), style: "glow" },
], { top: 1160, size: 96, until: A("e uma ausencia") - 0.05 });
K.hideMouth(t3, A("e uma ausencia"));
K.flash(A("apatia") - 0.12, { peak: 0.4 });

// ---------------------------------------------------------------- 4) 9,42 "É uma ausência de sentimentos" SPLIT: barras esvaziam
const t4 = A("e uma ausencia") - 0.1;
swap(false, 0, t4);
K.section({ kicker: "Apatia", title: "Ausência de sentimentos", acc: [0, 2] }, t4 + 0.1, { y: SPLIT_TOP, until: A("entao voce chega") - 0.15 });
const BAR = (cls, label, w) => `<div class="${cls}" style="margin-bottom:34px"><div style="display:flex;justify-content:space-between;font:700 30px/1 var(--fS);margin-bottom:12px"><span>${label}</span></div>
  <div style="height:30px;border-radius:15px;background:rgba(255,255,255,.08);overflow:hidden"><div class="fill" style="height:100%;width:${w}%;border-radius:15px;background:linear-gradient(90deg,var(--btnA),var(--btnB));box-shadow:var(--glow);transform-origin:0 50%"></div></div></div>`;
K.panel(`<div style="position:absolute;left:34px;right:34px;top:76px">${BAR("e1", "Alegria", 88)}${BAR("e2", "Raiva", 64)}${BAR("e3", "Medo", 74)}${BAR("e4", "Tristeza", 80)}
  <div class="foot" style="font:600 20px/1 var(--fM);letter-spacing:.1em;color:var(--muted)">ILUSTRAÇÃO CONCEITUAL · INTENSIDADE DOS SENTIMENTOS</div></div>`, A("e uma ausencia"), {
  box: { x: 90, y: 400, w: 900, h: 530 },
  steps: [
    { sel: ".e1", t: A("e uma ausencia"), anim: "slide", sfx: false },
    { sel: ".e2", t: A("e uma ausencia") + 0.25, anim: "slide", sfx: false },
    { sel: ".e3", t: A("e uma ausencia") + 0.5, anim: "slide", sfx: false },
    { sel: ".e4", t: A("e uma ausencia") + 0.75, anim: "slide", sfx: false },
    { sel: ".foot", t: A("sentimentos"), anim: "fade", sfx: false },
  ],
  until: A("entao voce chega") - 0.15,
});
TL.to(".e1 .fill, .e2 .fill, .e3 .fill, .e4 .fill", { scaleX: 0.03, duration: 0.9, ease: "power3.inOut", stagger: 0.1 }, A("de sentimentos"));
K.sfx("riser", A("de sentimentos") - 0.1, 0.22);

// ---------------------------------------------------------------- 5) 11,52 vô e avó depressivos FULL
const t5 = A("entao voce chega") - 0.1;
K.leak(t5 - 0.1, 0.55);
swap(true, 0, t5);
K.punch(A("entao voce chega"), 1.1);
K.pill("Um avô depressivo", A("depressivo"), { y: 1240, icon: "user", kind: "dark", up: true, until: A("o seu neto") - 0.05 });
K.pill("Uma avó depressiva", A("depressiva"), { y: 1350, icon: "user", kind: "dark", up: true, until: A("o seu neto") - 0.05 });

// ---------------------------------------------------------------- 6) 16,14 conversa: neto nasceu / "ahn" SPLIT
const t6 = A("o seu neto") - 0.1;
swap(false, 0, t6);
K.section({ kicker: "Na prática", title: "Tudo bem. Tanto faz.", acc: [2, 3] }, t6 + 0.1, { y: SPLIT_TOP, until: A("a mesma coisa") - 0.15 });
const ME = (cls, txt) => `<div class="${cls}" style="position:absolute;left:30px;max-width:560px;padding:11px 26px;border-radius:26px 26px 26px 6px;background:linear-gradient(90deg,var(--btnA),var(--btnB));font:700 32px/1.15 var(--fS);color:#111">${txt}</div>`;
const IT = (cls, txt) => `<div class="${cls}" style="position:absolute;right:30px;max-width:520px;padding:11px 26px;border-radius:26px 26px 6px 26px;background:rgba(255,255,255,.1);border:1.5px solid rgba(255,255,255,.2);font:600 32px/1.15 var(--fS);color:var(--muted)">${txt}</div>`;
const Y0 = 24, DY = 78;
K.panel(
  ME("m1", "Seu neto nasceu!").replace("<div", `<div`).replace("position:absolute;", `position:absolute;top:${Y0}px;`) +
  IT("r1", "Ahn... ahn...").replace("position:absolute;", `position:absolute;top:${Y0 + DY}px;`) +
  IT("r1b", "Tá bom.").replace("position:absolute;", `position:absolute;top:${Y0 + DY * 2}px;`) +
  ME("m2", "As coisas ficaram boas").replace("position:absolute;", `position:absolute;top:${Y0 + DY * 3}px;`) +
  IT("r2", "Ahn.").replace("position:absolute;", `position:absolute;top:${Y0 + DY * 4}px;`) +
  ME("m3", "As coisas ficaram ruins").replace("position:absolute;", `position:absolute;top:${Y0 + DY * 5}px;`) +
  IT("r3", "Ahn.").replace("position:absolute;", `position:absolute;top:${Y0 + DY * 6}px;`),
  A("o seu neto"), {
    box: { x: 90, y: 380, w: 900, h: 590 },
    steps: [
      { sel: ".m1", t: A("seu neto nasceu"), sfx: false },
      { sel: ".r1", t: A("ahn"), sfx: false },
      { sel: ".r1b", t: A("ta bom"), sfx: false },
      { sel: ".m2", t: A("as coisas ficaram boas"), sfx: false },
      { sel: ".r2", t: A("ahn", 3), sfx: false },
      { sel: ".m3", t: A("as coisas ficaram ruins"), sfx: false },
      { sel: ".r3", t: A("ahn", 4), sfx: "ding" },
    ],
    until: A("a mesma coisa") - 0.15,
  });

// ---------------------------------------------------------------- 7) 25,94 "A mesma coisa... no neutro... tanto faz" FULL
const t7 = A("a mesma coisa") - 0.1;
K.leak(t7 - 0.1, 0.5);
swap(true, 0, t7);
K.punch(A("a mesma coisa"), 1.12);
K.pill("A mesma reação", A("a mesma coisa") + 0.1, { y: 1360, icon: "check", kind: "dark", up: true, until: A("ta sempre") - 0.05 });
K.stack([
  { text: "sempre no", t: A("sempre no neutro"), style: "blur" },
  { text: "neutro", t: A("neutro"), style: "glow" },
], { top: 1130, size: 100, until: A("tanto faz") - 0.05 });
K.hideMouth(A("sempre no neutro") - 0.05, A("e uma ausencia", 2));
K.punch(A("tanto faz"), 1.18);
K.flash(A("tanto faz") - 0.1, { peak: 0.35 });
K.stack([
  { text: "tanto faz.", t: A("tanto faz"), style: "letters" },
  { text: "tanto faz.", t: A("tanto faz", 2), style: "glow" },
], { top: 1130, size: 100, gap: 118, until: A("e uma ausencia", 2) - 0.05 });

// ---------------------------------------------------------------- 8) 29,88 linha reta = apatia SPLIT
const t8 = A("e uma ausencia", 2) - 0.08;
swap(false, 0, t8);
K.section({ kicker: "Apatia", title: "A linha reta", acc: [1] }, t8 + 0.1, { y: SPLIT_TOP, until: A("entao isso e") - 0.15 });
K.panel(`<svg viewBox="0 0 840 360" style="position:absolute;left:30px;top:60px;width:840px;height:360px;overflow:visible">
    <line x1="0" y1="330" x2="840" y2="330" stroke="rgba(255,255,255,.15)" stroke-width="2"/>
    <line x1="0" y1="30" x2="0" y2="330" stroke="rgba(255,255,255,.15)" stroke-width="2"/>
    <path class="ln" d="M4 180 H836" stroke="var(--lav)" stroke-width="10" stroke-linecap="round" fill="none" style="filter:drop-shadow(0 0 10px rgba(var(--accRGB),.8))"/>
    <circle class="dot" cx="836" cy="180" r="14" fill="var(--lav)"/></svg>
  <div class="lb1" style="position:absolute;left:34px;top:30px;font:700 24px/1 var(--fM);letter-spacing:.14em;color:var(--muted)">INTENSIDADE EMOCIONAL</div>
  <div class="lb2" style="position:absolute;left:0;right:0;top:350px;text-align:center;font:900 54px/1 var(--fD);text-transform:uppercase;color:#fff;text-shadow:0 0 22px rgba(var(--accRGB),.7)">Neutro. Sem picos.</div>
  <div class="foot" style="position:absolute;left:34px;bottom:22px;font:600 20px/1 var(--fM);letter-spacing:.1em;color:var(--muted)">ILUSTRAÇÃO CONCEITUAL</div>`, A("e uma ausencia", 2), {
  box: { x: 90, y: 400, w: 900, h: 520 },
  steps: [
    { sel: ".lb1", t: A("e uma ausencia", 2), anim: "fade", sfx: false },
    { sel: ".ln", t: A("uma apatia nele"), anim: "draw", d: 1.0 },
    { sel: ".dot", t: A("uma apatia nele") + 1.0, sfx: false },
    { sel: ".lb2", t: A("de sentimentos", 2), sfx: false },
    { sel: ".foot", t: A("de sentimentos", 2) + 0.3, anim: "fade", sfx: false },
  ],
  until: A("entao isso e") - 0.15,
});

// ---------------------------------------------------------------- 9) 33,08 "isso é muito importante que a gente confunde" FULL
const t9 = A("entao isso e") - 0.1;
K.flash(t9, { peak: 0.4 });
swap(true, 0, t9);
K.punch(A("entao isso e"), 1.16);
K.stack([
  { text: "muito importante", t: A("muito importante", 2), style: "blur" },
  { text: "e se confunde", t: A("confunde"), style: "glow" },
], { top: 1150, size: 78, until: A("inclusive") - 0.05 });
K.hideMouth(t9, A("inclusive"));

// ---------------------------------------------------------------- 10) 35,76 diagnóstico errado SPLIT
const t10 = A("inclusive") - 0.1;
swap(false, 0, t10);
K.section({ kicker: "Cuidado", title: "Diagnóstico errado", acc: [1] }, t10 + 0.1, { y: SPLIT_TOP, until: A("eu estou depressivo") - 0.15 });
const XR = (cls, txt, ic) => `<div class="${cls}" style="position:absolute;left:30px;right:30px;display:flex;align-items:center;gap:26px;padding:26px 30px;border-radius:22px;background:rgba(255,255,255,.06);border:2px solid rgba(255,138,106,.55);font:800 44px/1.1 var(--fS)"><span style="flex:none;width:76px;height:76px;border-radius:50%;background:rgba(255,138,106,.18);display:flex;align-items:center;justify-content:center">${ico(ic, BAD, 46)}</span>${txt}</div>`;
K.panel(XR("d1", "Muito diagnóstico errado", "x").replace("position:absolute;", "position:absolute;top:50px;") +
  XR("d2", "Gente que se diagnostica sozinha com depressão", "user").replace("position:absolute;", "position:absolute;top:240px;"), A("inclusive"), {
  box: { x: 90, y: 400, w: 900, h: 480 },
  steps: [
    { sel: ".d1", t: A("diagnostico errado"), sfx: "stamp" },
    { sel: ".d2", t: A("se diagnostica"), sfx: false },
  ],
  until: A("eu estou depressivo") - 0.15,
});

// ---------------------------------------------------------------- 11) 40,38 "Eu estou depressivo porque só tô triste" FULL
const t11 = A("eu estou depressivo") - 0.1;
K.leak(t11 - 0.1, 0.5);
swap(true, 0, t11);
K.punch(A("eu estou depressivo"), 1.12);
K.stack([
  { text: "“estou depressivo”", t: A("eu estou depressivo"), style: "blur" },
  { text: "só tô triste", t: A("so to triste"), style: "glow" },
], { top: 1150, size: 68, until: A("e eu to triste") - 0.05 });
K.hideMouth(t11, A("e eu to triste"));

// ---------------------------------------------------------------- 12) 43,54 há uma semana / há um mês FULL (pills) + contador
K.punch(A("e eu to triste"), 1.06);
K.pill("Triste há 1 semana", A("uma semana"), { y: 1230, icon: "clock", kind: "dark", up: true, until: A("tristeza faz parte") - 0.05 });
K.pill("Triste há 1 mês", A("um mes"), { y: 1340, icon: "clock", kind: "dark", up: true, until: A("tristeza faz parte") - 0.05 });

// ---------------------------------------------------------------- 13) 46,34 "Tristeza faz parte dos sentimentos básicos" SPLIT
const t13 = A("tristeza faz parte") - 0.1;
swap(false, 0, t13);
K.section({ kicker: "Sentimentos básicos", title: "A tristeza faz parte", acc: [1, 2] }, t13 + 0.1, { y: SPLIT_TOP, until: A("a m") - 0.15 });
K.panel(`<div class="c" style="position:absolute;left:230px;top:70px;width:440px;height:260px;border-radius:30px;background:rgba(255,255,255,.07);border:2.5px solid rgba(var(--hiRGB),.6);box-shadow:var(--glow);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px;font:900 56px/1 var(--fD);text-transform:uppercase">${ico("chat", "var(--lav)", 80)}Tristeza</div>
  <div class="ok" style="position:absolute;left:0;right:0;top:370px;display:flex;justify-content:center"><span style="display:inline-flex;align-items:center;gap:16px;padding:14px 30px;border-radius:999px;background:rgba(var(--accRGB),.2);border:2px solid var(--acc);font:800 34px/1 var(--fS)">${ico("check", "#fff", 36)}Faz parte</span></div>`, A("tristeza faz parte"), {
  box: { x: 90, y: 400, w: 900, h: 500 },
  steps: [
    { sel: ".c", t: A("tristeza faz parte"), sfx: false },
    { sel: ".ok", t: A("faz parte"), sfx: "ding" },
  ],
  until: A("a m") - 0.15,
});

// ---------------------------------------------------------------- 14) 49,5 "um dia desastroso" FULL
const t14 = A("a m") - 0.1;
K.flash(t14, { peak: 0.35 });
swap(true, 0, t14);
K.punch(A("a m"), 1.14);
K.pill("Um dia desastroso", A("dia desastroso"), { y: 1280, icon: "bolt", kind: "dark", up: true, until: A("entao assim") - 0.05 });

// ---------------------------------------------------------------- 15) 54,18 caos / tranquilo / bom SPLIT
const t15 = A("entao assim") - 0.1;
swap(false, 0, t15);
K.section({ kicker: "Os dias", title: "Caos, calma e dia bom", acc: [0, 2, 4] }, t15 + 0.1, { y: SPLIT_TOP, until: A("e quando o dia") - 0.15 });
const DAY = (cls, txt, ic, col, top) => `<div class="${cls}" style="position:absolute;left:30px;right:30px;top:${top}px;display:flex;align-items:center;gap:26px;padding:22px 30px;border-radius:22px;background:rgba(255,255,255,.06);border:2px solid ${col};font:800 46px/1.1 var(--fS)"><span style="flex:none;width:76px;height:76px;border-radius:50%;background:rgba(255,255,255,.1);display:flex;align-items:center;justify-content:center">${ico(ic, col, 46)}</span>${txt}</div>`;
K.panel(DAY("g1", "Dia de caos", "bolt", BAD, 40) + DAY("g2", "Dia mais tranquilo", "eye", "#d1b383", 200) + DAY("g3", "Dia bom", "check", "var(--lav)", 360), A("entao assim"), {
  box: { x: 90, y: 400, w: 900, h: 540 },
  steps: [
    { sel: ".g1", t: A("um caos"), sfx: "stamp" },
    { sel: ".g2", t: A("mais tranquilo"), sfx: false },
    { sel: ".g3", t: A("que e bom"), sfx: "ding" },
  ],
  until: A("e quando o dia") - 0.15,
});

// ---------------------------------------------------------------- 16) 58,28 bom → ruim FULL (corrente)
const t16 = A("e quando o dia") - 0.1;
K.leak(t16 - 0.1, 0.5);
swap(true, 0, t16);
K.punch(A("e quando o dia"), 1.1);
K.chain([
  { text: "Dia bom", t: A("o dia ta bom"), icon: "check", kind: "dark" },
  { text: "Vai ficar ruim", t: A("vai ficar ruim"), icon: "bolt", kind: "dark" },
], { y: 1200, sep: "↓", gap: 100, up: true, until: A("e as coisas tem") - 0.05 });

// ---------------------------------------------------------------- 17) 62,34 oscilação SPLIT: onda
const t17 = A("e as coisas tem") - 0.1;
swap(false, 0, t17);
K.section({ kicker: "Normal", title: "Altos e baixos", acc: [0, 2] }, t17 + 0.1, { y: SPLIT_TOP, until: A("isso e o normal") - 0.15 });
K.panel(`<svg viewBox="0 0 840 340" style="position:absolute;left:30px;top:50px;width:840px;height:340px;overflow:visible">
    <line x1="0" y1="170" x2="840" y2="170" stroke="rgba(255,255,255,.15)" stroke-width="2" stroke-dasharray="8 10"/>
    <path class="wv" d="M0 170 C70 40 140 40 210 170 S350 300 420 170 S560 40 630 170 S770 300 840 170" stroke="var(--lav)" stroke-width="9" stroke-linecap="round" fill="none" style="filter:drop-shadow(0 0 10px rgba(var(--accRGB),.8))"/>
    <circle class="p1" cx="105" cy="75" r="14" fill="#fff"/><circle class="p2" cx="315" cy="265" r="14" fill="${BAD}"/>
  </svg>
  <div class="l1" style="position:absolute;left:46px;top:20px;font:800 30px/1 var(--fS)">Dia bom</div>
  <div class="l2" style="position:absolute;left:300px;top:395px;font:800 30px/1 var(--fS);color:${BAD}">Dia ruim</div>
  <div class="foot" style="position:absolute;right:34px;top:22px;font:600 20px/1 var(--fM);letter-spacing:.1em;color:var(--muted)">ILUSTRAÇÃO CONCEITUAL</div>`, A("e as coisas tem"), {
  box: { x: 90, y: 400, w: 900, h: 470 },
  steps: [
    { sel: ".wv", t: A("oscilacao") - 0.2, anim: "draw", d: 1.4 },
    { sel: ".p1", t: A("oscilacao") + 0.1, sfx: false },
    { sel: ".l1", t: A("oscilacao") + 0.1, anim: "fade", sfx: false },
    { sel: ".p2", t: A("oscilacao") + 0.6, sfx: false },
    { sel: ".l2", t: A("oscilacao") + 0.6, anim: "fade", sfx: false },
    { sel: ".foot", t: A("oscilacao") + 0.9, anim: "fade", sfx: false },
  ],
  until: A("isso e o normal") - 0.15,
});

// ---------------------------------------------------------------- 18) 65,16 "Isso é o normal" FULL carimbo
const t18 = A("isso e o normal") - 0.1;
swap(true, 0, t18);
K.punch(A("isso e o normal"), 1.16);
K.stamp("NORMAL ✓", A("normal"), { x: 360, y: 1230, rot: -6, until: A("ate dentro") - 0.05 });
K.hideMouth(A("normal") - 0.05, A("ate dentro") - 0.2);

// ---------------------------------------------------------------- 19) 66,96 sociedade moderna / muito tempo atrás SPLIT: linha do tempo
const t19 = A("ate dentro") - 0.1;
swap(false, 0, t19);
K.section({ kicker: "Sempre foi assim", title: "Hoje e há muito tempo", acc: [2, 4] }, t19 + 0.1, { y: SPLIT_TOP, until: A("imagina nossos") - 0.15 });
K.panel(`<svg viewBox="0 0 840 200" style="position:absolute;left:30px;top:150px;width:840px;height:200px;overflow:visible">
    <path class="tline" d="M60 100 H780" stroke="var(--lav)" stroke-width="8" stroke-linecap="round" stroke-dasharray="2 18" fill="none"/>
    <circle class="n1" cx="780" cy="100" r="28" fill="var(--acc)" stroke="#fff" stroke-width="4"/>
    <circle class="n2" cx="60" cy="100" r="28" fill="#d1b383" stroke="#fff" stroke-width="4"/></svg>
  <div class="t1" style="position:absolute;right:20px;top:60px;width:300px;text-align:center;font:800 36px/1.1 var(--fS)">Sociedade<br>moderna</div>
  <div class="t2" style="position:absolute;left:20px;top:60px;width:300px;text-align:center;font:800 36px/1.1 var(--fS)">Há muito<br>tempo atrás</div>
  <div class="t3" style="position:absolute;left:0;right:0;top:360px;text-align:center;font:900 52px/1 var(--fD);text-transform:uppercase;color:var(--lav);text-shadow:0 0 22px rgba(var(--accRGB),.6)">Mesma oscilação</div>`, A("ate dentro"), {
  box: { x: 90, y: 400, w: 900, h: 500 },
  steps: [
    { sel: ".n1", t: A("sociedade moderna"), sfx: false },
    { sel: ".t1", t: A("sociedade moderna"), anim: "fade", sfx: false },
    { sel: ".tline", t: A("como tambem"), anim: "draw", d: 1.4 },
    { sel: ".n2", t: A("ha muito tempo") + 0.1, sfx: false },
    { sel: ".t2", t: A("ha muito tempo"), anim: "fade", sfx: false },
    { sel: ".t3", t: A("tempo atras"), sfx: "ding" },
  ],
  until: A("imagina nossos") - 0.15,
});

// ---------------------------------------------------------------- 20) 73,18 "nossos avós lá, agricultores" FULL
const t20 = A("imagina nossos") - 0.1;
K.leak(t20 - 0.1, 0.5);
swap(true, 0, t20);
K.punch(A("imagina nossos"), 1.12);
K.stack([
  { text: "nossos avós", t: A("nossos avos"), style: "blur" },
  { text: "agricultores", t: A("agricultores"), style: "glow" },
], { top: 1150, size: 90, until: A("tinha dia que plantava nascia") - 0.05 });
K.hideMouth(t20, A("tinha dia que plantava nascia"));

// ---------------------------------------------------------------- 21) 76,4 plantava nascia / praga / deu certo SPLIT: 3 cartões
const t21 = A("tinha dia que plantava nascia") - 0.1;
swap(false, 0, t21);
K.section({ kicker: "Na roça", title: "Dia de colheita, dia de praga", acc: [2, 5] }, t21 + 0.1, { y: SPLIT_TOP, size: 50, until: A("voce rezava") - 0.15 });
const CARD = (cls, left, txt, ic, col) => `<div class="${cls}" style="position:absolute;left:${left}px;top:60px;width:270px;height:330px;border-radius:24px;background:rgba(255,255,255,.07);border:2.5px solid ${col};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:22px;text-align:center;font:800 36px/1.12 var(--fS);padding:0 14px">${ico(ic, col, 76)}${txt}</div>`;
K.panel(CARD("k1", 28, "Plantava, nascia", "check", "var(--lav)") + CARD("k2", 315, "Plantava, vinha praga", "x", BAD) + CARD("k3", 602, "Dava certo", "check", "var(--lav)"), A("tinha dia que plantava nascia"), {
  box: { x: 90, y: 400, w: 900, h: 450 },
  steps: [
    { sel: ".k1", t: A("plantava nascia"), sfx: false },
    { sel: ".k2", t: A("plantava vinha praga"), sfx: "stamp" },
    { sel: ".k3", t: A("dava certo"), sfx: "ding" },
  ],
  until: A("voce rezava") - 0.15,
});

// ---------------------------------------------------------------- 22) 79,6 "rezava pra chover" FULL
const t22 = A("voce rezava") - 0.1;
swap(true, 0, t22);
K.punch(A("voce rezava"), 1.16);
K.stack([
  { text: "rezava pra", t: A("rezava pra chover"), style: "blur" },
  { text: "chover", t: A("pra chover"), style: "glow" },
], { top: 1150, size: 96, until: A("quando chovia") - 0.05 });
K.hideMouth(t22, A("quando chovia"));

// ---------------------------------------------------------------- 23) 80,96 chuva → sol SPLIT
const t23 = A("quando chovia") - 0.1;
swap(false, 0, t23);
K.section({ kicker: "O ciclo", title: "Chuva e sol", acc: [0, 2] }, t23 + 0.1, { y: SPLIT_TOP, until: A("exato") - 0.15 });
const drops = [0, 1, 2, 3, 4].map((i) => `<line class="dr" x1="${100 + i * 62}" y1="190" x2="${88 + i * 62}" y2="250" stroke="#7fb8ff" stroke-width="8" stroke-linecap="round"/>`).join("");
const rays = [0, 1, 2, 3, 4, 5, 6, 7].map((i) => { const a = (i * Math.PI) / 4, x1 = 640 + Math.cos(a) * 96, y1 = 150 + Math.sin(a) * 96, x2 = 640 + Math.cos(a) * 140, y2 = 150 + Math.sin(a) * 140; return `<line class="ry" x1="${x1.toFixed(0)}" y1="${y1.toFixed(0)}" x2="${x2.toFixed(0)}" y2="${y2.toFixed(0)}" stroke="var(--lav)" stroke-width="9" stroke-linecap="round"/>`; }).join("");
K.panel(`<svg viewBox="0 0 900 360" style="position:absolute;left:0;top:30px;width:900px;height:360px;overflow:visible">
    <g class="cloud"><path d="M110 170 a50 50 0 0 1 20 -96 a70 70 0 0 1 130 -10 a58 58 0 0 1 60 106 z" fill="rgba(255,255,255,.14)" stroke="#fff" stroke-width="5" stroke-linejoin="round" transform="translate(30,20)"/></g>
    ${drops}
    <circle class="sun" cx="640" cy="150" r="64" fill="var(--acc)" stroke="#fff" stroke-width="5" style="filter:drop-shadow(0 0 22px rgba(var(--accRGB),.9))"/>${rays}
  </svg>
  <div class="t1" style="position:absolute;left:60px;top:380px;font:900 48px/1 var(--fD);text-transform:uppercase;color:#7fb8ff">Chuva</div>
  <div class="t2" style="position:absolute;right:120px;top:380px;font:900 48px/1 var(--fD);text-transform:uppercase;color:var(--lav)">Sol</div>`, A("quando chovia"), {
  box: { x: 90, y: 400, w: 900, h: 480 },
  steps: [
    { sel: ".cloud", t: A("quando chovia"), sfx: false },
    { sel: ".dr", t: A("quando chovia") + 0.15, anim: "fade", sfx: false },
    { sel: ".t1", t: A("nao parava"), anim: "fade", sfx: false },
    { sel: ".sun", t: A("rezar pra ter sol"), sfx: "ding" },
    { sel: ".ry", t: A("sol"), anim: "fade", sfx: false },
    { sel: ".t2", t: A("sol"), anim: "fade", sfx: false },
  ],
  until: A("exato") - 0.15,
});

// ---------------------------------------------------------------- 24) 83,78 fecho FULL
const t24 = A("exato") - 0.1;
K.flash(t24, { peak: 0.4 });
swap(true, 0, t24);
K.punch(A("exato"), 1.16);
K.stack([
  { text: "depressão", t: A("exato"), style: "blur" },
  { text: "é apatia", t: A("exato", 2), style: "glow" },
], { top: 1160, size: 96 });
K.hideMouth(t24, 86);

// legenda que segue a boca (por último)
K.mouthCaps({ accent: ["depressão", "tristeza", "apatia", "ausência", "sentimentos", "diagnóstico", "oscilação", "normal", "caos", "tranquilo", "chover", "sol", "neutro", "faz", "triste"] });
