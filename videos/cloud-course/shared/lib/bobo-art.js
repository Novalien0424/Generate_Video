/* bobo-art.js — 波波線 shared drawings: flat pictures in the station language (3 px ink line, flat
   tea-tone and white fills, no shading, no perspective), small glyphs, the storefront, 小單's mini.
   Every function returns SVG markup (no <svg> wrapper) for a stated viewBox. Our own drawings only:
   no stock icons, no brands. */
(function () {
  "use strict";
  const B = window.Bobo;
  const INK = "#111827", MILK = "#C9A27E", MATCHA = "#7FB77E", W = "#FFFFFF", ORDER = "#FF6B3D", RULE = "#E5E7EB", INK2 = "#4B5563", CANVAS = "#FAFAF7";
  const S3 = 'stroke="' + INK + '" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"';

  // ---------------------------------------------------------------- station pictures, viewBox 0 0 300 220
  const PIC = {};
  // 前端 = the counter: menu board on the wall, the order screen, a cup, the counter front
  PIC.counter = () =>
    '<g ' + S3 + '>' +
    '<path d="M8 202 H292" fill="none"/>' +
    '<rect x="150" y="16" width="130" height="78" rx="6" fill="' + INK + '"/>' +
    '<path d="M166 36 H218 M166 54 H206 M166 72 H222" stroke="' + W + '" stroke-width="5" fill="none"/>' +
    '<path d="M238 34 L242 76 H260 L264 34 Z" fill="' + MILK + '" stroke="' + W + '"/>' +
    '<rect x="40" y="58" width="78" height="52" rx="7" fill="' + W + '"/>' +
    '<rect x="49" y="67" width="60" height="34" rx="3" fill="' + MATCHA + '"/>' +
    '<path d="M79 110 L72 124 M79 110 L86 124" fill="none"/>' +
    '<path d="M192 124 L187 90 H219 L214 124 Z" fill="' + W + '"/>' +
    '<path d="M189.6 108 L192 124 H214 L216.4 108 Z" fill="' + MILK + '"/>' +
    '<path d="M184 90 H222" stroke-width="5" fill="none"/><path d="M209 90 L215 72" fill="none"/>' +
    '<rect x="16" y="124" width="268" height="16" rx="4" fill="' + W + '"/>' +
    '<rect x="26" y="140" width="248" height="62" fill="' + MILK + '"/>' +
    '<path d="M67 140 V202 M108 140 V202 M150 140 V202 M191 140 V202 M232 140 V202" fill="none"/>' +
    "</g>";
  // 後端 = the bar: jars on the shelf, the rule card, the shaker on the bar top
  PIC.bar = () =>
    '<g ' + S3 + '>' +
    '<path d="M8 202 H292" fill="none"/>' +
    '<path d="M22 66 H176" fill="none" stroke-width="4"/>' +
    '<rect x="34" y="20" width="36" height="46" rx="7" fill="' + MATCHA + '"/><rect x="31" y="13" width="42" height="9" rx="3" fill="' + W + '"/>' +
    '<rect x="82" y="28" width="32" height="38" rx="7" fill="' + MILK + '"/><rect x="79" y="21" width="38" height="9" rx="3" fill="' + W + '"/>' +
    '<rect x="126" y="24" width="38" height="42" rx="7" fill="' + W + '"/><rect x="123" y="17" width="44" height="9" rx="3" fill="' + W + '"/>' +
    '<g fill="' + INK + '" stroke="none"><circle cx="136" cy="56" r="4"/><circle cx="146" cy="58" r="4"/><circle cx="156" cy="56" r="4"/><circle cx="141" cy="48" r="4"/><circle cx="151" cy="48" r="4"/></g>' +
    '<rect x="196" y="12" width="78" height="96" rx="6" fill="' + W + '"/><rect x="221" y="6" width="28" height="12" rx="3" fill="' + INK + '"/>' +
    '<path d="M207 36 L212 41 L221 30 M207 60 L212 65 L221 54 M207 84 L212 89 L221 78" fill="none" stroke-width="4"/>' +
    '<path d="M230 37 H262 M230 61 H258 M230 85 H262" fill="none"/>' +
    '<path d="M108 132 L103 84 H135 L130 132 Z" fill="' + W + '"/><rect x="100" y="70" width="38" height="16" rx="5" fill="' + W + '"/><rect x="112" y="58" width="14" height="13" rx="3" fill="' + INK + '"/>' +
    '<path d="M166 132 L162 104 H188 L184 132 Z" fill="' + MILK + '"/><path d="M158 104 H192" stroke-width="5" fill="none"/>' +
    '<rect x="16" y="132" width="268" height="16" rx="4" fill="' + W + '"/>' +
    '<rect x="26" y="148" width="248" height="54" fill="' + MILK + '"/><rect x="26" y="148" width="248" height="13" fill="' + MATCHA + '"/>' +
    "</g>";
  // 資料庫 = the ledger: an open book with ruled rows and a header band
  PIC.ledger = () =>
    '<g ' + S3 + '>' +
    '<path d="M8 202 H292" fill="none"/>' +
    '<path d="M150 46 Q100 30 30 40 V180 Q100 170 150 188 Z" fill="' + W + '"/>' +
    '<path d="M150 46 Q200 30 270 40 V180 Q200 170 150 188 Z" fill="' + W + '"/>' +
    '<path d="M44 62 Q96 54 138 66 M44 88 Q96 80 138 92 M44 114 Q96 106 138 118 M44 140 Q96 132 138 144" fill="none"/>' +
    '<rect x="162" y="56" width="96" height="20" rx="3" fill="' + MILK + '"/>' +
    '<path d="M162 98 H258 M162 120 H258 M162 142 H258 M196 56 V160" fill="none"/>' +
    '<path d="M214 40 V198 L222 190 L230 198 V38" fill="' + MATCHA + '"/>' +
    '<path d="M246 196 L286 146 L294 152 L254 202 Z" fill="' + W + '"/>' +
    "</g>";
  // 儲存空間 = the stockroom shelves: photo, film, invoice, boxes
  PIC.stock = () =>
    '<g ' + S3 + '>' +
    '<rect x="22" y="12" width="14" height="192" rx="3" fill="' + MILK + '"/><rect x="264" y="12" width="14" height="192" rx="3" fill="' + MILK + '"/>' +
    '<rect x="36" y="72" width="228" height="10" fill="' + MILK + '"/><rect x="36" y="138" width="228" height="10" fill="' + MILK + '"/><rect x="36" y="194" width="228" height="10" fill="' + MILK + '"/>' +
    '<rect x="50" y="28" width="56" height="44" rx="3" fill="' + W + '"/><path d="M50 42 H106" fill="none"/>' +
    '<rect x="116" y="40" width="44" height="32" rx="3" fill="' + MILK + '"/>' +
    '<rect x="172" y="22" width="78" height="50" rx="4" fill="' + W + '"/><path d="M180 64 L198 44 L210 56 L220 46 L242 64" fill="none"/><circle cx="232" cy="34" r="6" fill="' + MILK + '"/>' +
    '<circle cx="80" cy="108" r="27" fill="' + W + '"/><circle cx="80" cy="108" r="6" fill="' + INK + '"/><circle cx="80" cy="91" r="6" fill="' + CANVAS + '"/><circle cx="96" cy="113" r="6" fill="' + CANVAS + '"/><circle cx="64" cy="113" r="6" fill="' + CANVAS + '"/>' +
    '<path d="M128 90 H160 L170 100 V138 H128 Z" fill="' + W + '"/><path d="M160 90 V100 H170 M136 112 H160 M136 124 H156" fill="none"/>' +
    '<rect x="184" y="100" width="66" height="38" rx="3" fill="' + MILK + '"/><rect x="204" y="110" width="26" height="16" rx="2" fill="' + W + '"/>' +
    '<rect x="50" y="160" width="70" height="34" rx="3" fill="' + W + '"/><rect x="130" y="166" width="48" height="28" rx="3" fill="' + MILK + '"/><rect x="190" y="156" width="60" height="38" rx="3" fill="' + W + '"/>' +
    "</g>";
  // 菜單服務 = the menu board on an easel
  PIC.menu = () =>
    '<g ' + S3 + '>' +
    '<path d="M8 202 H292" fill="none"/>' +
    '<path d="M104 202 L130 140 M196 202 L170 140 M150 202 V150" fill="none" stroke-width="5"/>' +
    '<rect x="66" y="16" width="168" height="134" rx="8" fill="' + INK + '" stroke="' + MILK + '" stroke-width="8"/>' +
    '<g stroke="' + W + '" fill="none"><path d="M88 34 L91 60 H105 L108 34 Z"/><path d="M88 74 L91 100 H105 L108 74 Z"/><path d="M88 114 L91 136 H105 L108 114 Z" /></g>' +
    '<path d="M122 48 H210 M122 88 H198 M122 126 H206" stroke="' + W + '" stroke-width="5" fill="none"/>' +
    "</g>";
  // 訂單服務 = the order spike with slips on it
  const slip = (tx, ty, rot) =>
    '<g transform="translate(' + tx + " " + ty + ") rotate(" + rot + ')">' +
    '<path d="M-46 -28 H46 V20 L38.3 28 L30.7 20 L23 28 L15.3 20 L7.7 28 L0 20 L-7.7 28 L-15.3 20 L-23 28 L-30.7 20 L-38.3 28 L-46 20 Z" fill="' + W + '"/>' +
    '<path d="M-46 -28 H46 V-18 H-46 Z" fill="' + ORDER + '"/><path d="M-30 -2 H30 M-30 10 H10" fill="none"/></g>';
  PIC.spike = () =>
    '<g ' + S3 + '>' +
    '<path d="M8 202 H292" fill="none"/>' +
    '<ellipse cx="150" cy="190" rx="72" ry="12" fill="' + MILK + '"/>' +
    slip(150, 152, -6) + slip(150, 108, 5) + slip(150, 64, -3) +
    '<path d="M150 186 V20" fill="none" stroke-width="5"/>' +
    "</g>";
  // 付款服務 = the till
  PIC.till = () =>
    '<g ' + S3 + '>' +
    '<path d="M8 202 H292" fill="none"/>' +
    '<rect x="164" y="16" width="104" height="50" rx="6" fill="' + INK + '"/><rect x="178" y="31" width="58" height="18" rx="3" fill="' + W + '" stroke="none"/>' +
    '<path d="M216 66 V90" fill="none" stroke-width="6"/>' +
    '<path d="M40 90 H262 L278 166 H24 Z" fill="' + MILK + '"/>' +
    '<g fill="' + W + '"><rect x="64" y="104" width="26" height="16" rx="3"/><rect x="98" y="104" width="26" height="16" rx="3"/><rect x="132" y="104" width="26" height="16" rx="3"/>' +
    '<rect x="60" y="130" width="26" height="16" rx="3"/><rect x="94" y="130" width="26" height="16" rx="3"/><rect x="128" y="130" width="26" height="16" rx="3"/><rect x="186" y="110" width="58" height="36" rx="4"/></g>' +
    '<rect x="26" y="166" width="250" height="32" rx="4" fill="' + W + '"/><path d="M128 182 H174" fill="none" stroke-width="5"/>' +
    "</g>";
  // 通知服務 = the service bell
  PIC.bell = () =>
    '<g ' + S3 + '>' +
    '<path d="M8 202 H292" fill="none"/>' +
    '<rect x="66" y="170" width="168" height="24" rx="6" fill="' + MILK + '"/>' +
    '<path d="M82 170 Q82 88 150 88 Q218 88 218 170 Z" fill="' + W + '"/>' +
    '<path d="M108 152 Q110 118 138 106" fill="none"/>' +
    '<rect x="143" y="72" width="14" height="18" rx="2" fill="' + INK + '"/><ellipse cx="150" cy="70" rx="20" ry="7" fill="' + INK + '"/>' +
    '<path d="M232 96 L258 78 M240 124 L272 120 M68 96 L42 78 M60 124 L28 120" fill="none" stroke-width="5"/>' +
    "</g>";
  // unit 2: one large 後端 with four bays (menu, spike, till, bell), viewBox 0 0 640 220
  PIC.bar4 = () => {
    const bay = (k, i) => '<g transform="translate(' + (20 + i * 150) + ' 18) scale(0.5)">' + PIC[k]().replace(/<path d="M8 202 H292" fill="none"\/>/, "") + "</g>";
    return '<g ' + S3 + '>' +
      '<path d="M8 202 H632" fill="none"/>' +
      bay("menu", 0) + bay("spike", 1) + bay("till", 2) + bay("bell", 3) +
      '<path d="M170 20 V132 M320 20 V132 M470 20 V132" fill="none" stroke-width="5"/>' +
      '<rect x="14" y="132" width="612" height="16" rx="4" fill="' + W + '"/>' +
      '<rect x="24" y="148" width="592" height="54" fill="' + MILK + '"/><rect x="24" y="148" width="592" height="13" fill="' + MATCHA + '"/>' +
      "</g>";
  };
  PIC.size = { bar4: [640, 220] };
  B.PIC = PIC;
  B.pic = (kind) => (PIC[kind] ? PIC[kind]() : "");
  B.picSize = (kind) => PIC.size[kind] || [300, 220];

  // ---------------------------------------------------------------- the storefront, viewBox 0 0 640 560
  // pieces (class p-*): ground, wall, roof, awning, window, door, deco — assembled in that order.
  B.storefrontArt = () => {
    let aw = "";
    for (let i = 0; i < 8; i++) {
      const x = 40 + i * 70, fc = i % 2 ? MATCHA : W;
      aw += '<path d="M' + x + " 200 H" + (x + 70) + " V250 A35 18 0 0 1 " + x + ' 250 Z" fill="' + fc + '"/>';
    }
    return '<g ' + S3 + '>' +
      '<g class="p-ground"><path d="M0 540 H640" fill="none" stroke-width="4"/></g>' +
      '<g class="p-wall"><rect x="40" y="150" width="560" height="390" fill="' + MILK + '"/></g>' +
      '<g class="p-roof"><rect x="22" y="128" width="596" height="28" rx="5" fill="' + INK + '"/></g>' +
      '<g class="p-window"><rect x="76" y="296" width="304" height="210" rx="10" fill="' + W + '"/>' +
      '<rect x="96" y="420" width="264" height="22" rx="4" fill="' + W + '"/><rect x="104" y="442" width="248" height="64" fill="' + MILK + '"/>' +
      '<path d="M150 442 V506 M200 442 V506 M250 442 V506 M300 442 V506" fill="none"/>' +
      '<path d="M268 420 L263 386 H293 L288 420 Z" fill="' + W + '"/><path d="M265.4 404 L268 420 H288 L290.6 404 Z" fill="' + MILK + '"/><path d="M260 386 H296" stroke-width="5" fill="none"/>' +
      '<rect x="120" y="326" width="96" height="62" rx="6" fill="' + INK + '"/><path d="M134 344 H190 M134 362 H178" stroke="' + W + '" stroke-width="5" fill="none"/></g>' +
      '<g class="p-door"><rect x="420" y="296" width="140" height="244" rx="10" fill="' + W + '"/><rect x="440" y="318" width="100" height="112" rx="8" fill="' + CANVAS + '"/><circle cx="536" cy="470" r="7" fill="' + INK + '"/></g>' +
      '<g class="p-awning">' + aw + '<path d="M40 200 H600" fill="none"/></g>' +
      '<g class="p-deco"><path d="M392 540 L396 500 H412 L416 540 Z" fill="' + MILK + '"/><ellipse cx="398" cy="488" rx="10" ry="18" fill="' + MATCHA + '"/><ellipse cx="412" cy="484" rx="9" ry="20" fill="' + MATCHA + '"/>' +
      '<path d="M574 540 L578 500 H594 L598 540 Z" fill="' + MILK + '"/><ellipse cx="580" cy="486" rx="10" ry="19" fill="' + MATCHA + '"/><ellipse cx="594" cy="490" rx="9" ry="16" fill="' + MATCHA + '"/></g>' +
      "</g>";
  };

  // ---------------------------------------------------------------- glyphs, viewBox -32 -32 64 64
  const G = {};
  G.cup = () => '<g ' + S3 + '><path d="M-16 -16 L-12 28 H12 L16 -16 Z" fill="' + W + '"/><path d="M-14.2 4 L-12 28 H12 L14.2 4 Z" fill="' + MILK + '"/><path d="M-20 -16 H20" stroke-width="5"/><path d="M6 -16 L12 -30" fill="none"/>' +
    '<g fill="' + INK + '" stroke="none"><circle cx="-5" cy="22" r="3.2"/><circle cx="3" cy="23" r="3.2"/><circle cx="-1" cy="16" r="3.2"/></g></g>';
  G.shaker = () => '<g ' + S3 + '><path d="M-14 28 L-18 -10 H18 L14 28 Z" fill="' + W + '"/><rect x="-20" y="-22" width="40" height="14" rx="5" fill="' + W + '"/><rect x="-7" y="-31" width="14" height="10" rx="3" fill="' + INK + '"/><path d="M-12 6 H12" fill="none"/></g>';
  G.pricetag = () => '<g ' + S3 + '><path d="M-6 -28 H26 V4 L-8 30 L-30 8 Z" fill="' + MILK + '" transform="rotate(8)"/><circle cx="14" cy="-16" r="5" fill="' + W + '"/>' +
    '<path d="M4 -2 C-2 -8 -12 -4 -8 2 C-4 8 6 6 2 14 C-2 20 -12 16 -14 12 M-5 -8 L-5 20" fill="none" stroke-width="4" transform="translate(-2 0)"/></g>';
  G.code = () => '<g ' + S3 + ' fill="none" stroke-width="6"><rect x="-30" y="-26" width="60" height="52" rx="8" fill="' + W + '" stroke-width="3"/><path d="M-9 -12 L-20 0 L-9 12 M9 -12 L20 0 L9 12 M4 -16 L-4 16"/></g>';
  G.photo = () => '<g ' + S3 + '><rect x="-28" y="-22" width="56" height="44" rx="5" fill="' + W + '"/><path d="M-22 16 L-8 0 L2 10 L10 2 L22 16" fill="none"/><circle cx="12" cy="-10" r="5" fill="' + MILK + '"/></g>';
  G.video = () => '<g ' + S3 + '><rect x="-28" y="-22" width="56" height="44" rx="5" fill="' + W + '"/><path d="M-8 -11 L12 0 L-8 11 Z" fill="' + INK + '"/><path d="M-28 -12 H28 M-28 12 H28" fill="none"/></g>';
  G.invoice = () => '<g ' + S3 + '><path d="M-20 -28 H20 V24 L14 30 L8 24 L2 30 L-4 24 L-10 30 L-16 24 L-20 28 Z" fill="' + W + '"/><path d="M-12 -16 H12 M-12 -6 H12 M-12 4 H6" fill="none"/></g>';
  G.clock = () => '<g ' + S3 + '><circle r="28" fill="' + W + '"/><path class="g-hand" d="M0 0 V-18" fill="none" stroke-width="5"/><path d="M0 0 H12" fill="none" stroke-width="5"/><circle r="3.5" fill="' + INK + '"/></g>';
  G.machine = () => '<g ' + S3 + '><rect x="-30" y="-26" width="60" height="52" rx="6" fill="' + W + '"/><path d="M-30 -8 H30 M-30 10 H30" fill="none"/>' +
    '<g fill="' + INK + '" stroke="none"><circle cx="18" cy="-17" r="3.5"/><circle cx="18" cy="1" r="3.5"/><circle cx="18" cy="19" r="3.5"/></g><path d="M-20 -17 H4 M-20 1 H4 M-20 19 H4" fill="none"/></g>';
  G.card = () => '<g ' + S3 + '><rect x="-30" y="-20" width="60" height="40" rx="6" fill="' + W + '"/><rect x="-30" y="-10" width="60" height="9" fill="' + INK + '"/><rect x="-22" y="6" width="16" height="9" rx="2" fill="' + MILK + '"/></g>';
  G.jar = () => '<g ' + S3 + '><rect x="-20" y="-20" width="40" height="48" rx="8" fill="' + W + '"/><rect x="-23" y="-28" width="46" height="10" rx="3" fill="' + MILK + '"/>' +
    '<g fill="' + INK + '" stroke="none"><circle cx="-8" cy="20" r="4.5"/><circle cx="4" cy="21" r="4.5"/><circle cx="-2" cy="10" r="4.5"/><circle cx="10" cy="11" r="4.5"/><circle cx="-11" cy="9" r="4.5"/></g></g>';
  G.bell = () => '<g ' + S3 + '><rect x="-24" y="14" width="48" height="9" rx="3" fill="' + MILK + '"/><path d="M-19 14 Q-19 -14 0 -14 Q19 -14 19 14 Z" fill="' + W + '"/><rect x="-3" y="-22" width="6" height="8" fill="' + INK + '"/><path d="M24 -10 L30 -16 M-24 -10 L-30 -16" fill="none"/></g>';
  G.parcel = () => '<g ' + S3 + '><rect x="-28" y="-22" width="56" height="48" rx="4" fill="' + MILK + '"/><path d="M0 -22 V26 M-28 0 H28" fill="none" stroke="' + INK + '" stroke-width="4"/></g>';
  B.GLYPH = G;
  B.glyphSvg = (kind) => (G[kind] ? G[kind]() : "");

  // ---------------------------------------------------------------- drinks for the phone's photo tiles, viewBox -60 -70 120 140
  B.drink = (fill, top, pearls) =>
    '<g ' + S3 + '>' +
    '<path d="M-30 -36 L-24 56 H24 L30 -36 Z" fill="' + W + '"/>' +
    '<path d="M-28.6 -14 L-24 56 H24 L28.6 -14 Z" fill="' + fill + '"/>' +
    (top ? '<path d="M-29.8 -32 L-28.6 -14 H28.6 L29.8 -32 Z" fill="' + top + '"/>' : "") +
    '<path d="M-36 -36 H36" stroke-width="7" fill="none"/><path d="M12 -36 L22 -62" stroke-width="6" fill="none"/>' +
    (pearls ? '<g fill="' + INK + '" stroke="none"><circle cx="-11" cy="44" r="6"/><circle cx="3" cy="46" r="6"/><circle cx="15" cy="42" r="6"/><circle cx="-5" cy="32" r="6"/><circle cx="9" cy="31" r="6"/></g>' : "") +
    "</g>";
  B.DRINKS = [[MILK, null, true], [MATCHA, W, false], [INK2, MILK, false], [W, MILK, true]];

  // ---------------------------------------------------------------- 小單 at badge size (feet at 0,0; top at -150)
  B.SLIP = "M-50 -136 Q-50 -150 -36 -150 L36 -150 Q50 -150 50 -136 L50 -24 L41.7 -16 L33.3 -24 L25 -16 L16.7 -24 L8.3 -16 L0 -24 L-8.3 -16 L-16.7 -24 L-25 -16 L-33.3 -24 L-41.7 -16 L-50 -24 Z";
  B.CAP = "M-50 -136 Q-50 -150 -36 -150 L36 -150 Q50 -150 50 -136 L50 -126 L-50 -126 Z";
  B.danMini = () =>
    '<path d="' + B.SLIP + '" fill="' + W + '"/><path d="' + B.CAP + '" fill="' + INK + '"/>' +
    '<path d="' + B.SLIP + '" fill="none" stroke="' + INK + '" stroke-width="6" stroke-linejoin="round"/>' +
    '<ellipse cx="-17" cy="-92" rx="7" ry="10" fill="' + INK + '"/><ellipse cx="17" cy="-92" rx="7" ry="10" fill="' + INK + '"/>' +
    '<path d="M-11 -68 Q0 -58 11 -68" fill="none" stroke="' + INK + '" stroke-width="6" stroke-linecap="round"/>';
})();
