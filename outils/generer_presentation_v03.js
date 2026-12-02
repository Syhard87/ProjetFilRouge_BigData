// Présentation de référence V03 (Temps 1 → Temps 4 + parties de chacun) — Projet fil rouge GlobalTech RH
// Usage : NODE_PATH=<node_modules avec pptxgenjs, react, react-icons, sharp> PPTX_SKILL=<dossier du skill pptx> OUT=deck.pptx VIDEO=<vidéo .mp4> POSTER=<couverture .jpg> MEDIAS=12_Soutenance/medias node outils/generer_presentation_v03.js
const path = require('path');
const fs = require('fs');
const pptxgen = require('pptxgenjs');
const React = require('react');
const ReactDOMServer = require('react-dom/server');
const sharp = require('sharp');
const fa = require('react-icons/fa6');
const { applyTheme } = require(process.env.PPTX_SKILL + '/scripts/apply_theme.js');

const OUT = process.env.OUT;
const VIDEO = process.env.VIDEO;
const POSTER = process.env.POSTER;
const MEDIAS = process.env.MEDIAS;

const THEME = {
  name: 'GlobalTech RH', headFontFace: 'Cambria', bodyFontFace: 'Calibri',
  colors: { dk1: '0B3C49', lt1: 'FFFFFF', dk2: '082B35', lt2: 'E8F1F2', accent1: 'F2A541', accent2: 'E76F51',
    accent3: '2A9D8F', accent4: '6C7BD9', accent5: 'C9824A', accent6: 'AEB8C2', hlink: '2A9D8F', folHlink: '6C7BD9' },
};
const HEX = { night: '0B3C49', deep: '082B35', ice: 'E8F1F2', amber: 'F2A541', coral: 'E76F51', teal: '2A9D8F', indigo: '6C7BD9', muted: '5E7A82', grey: 'B9C6CA' };

const pres = new pptxgen();
pres.layout = 'LAYOUT_16x9'; // 10 x 5.625
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = 'Projet fil rouge — GlobalTech RH — présentation de référence V03';
pres.author = 'Équipe RH : Antoine, Suzanne, Hugo, Alexandre';
const C = pres.SchemeColor;

// Membres : couleur de schéma, hex (pour les icônes), icône
const TEAM = {
  hugo: { name: 'Hugo', role: 'Business Analyst', color: C.accent1, hex: HEX.amber, icon: fa.FaComments },
  alexandre: { name: 'Alexandre', role: 'Qualité, tests, sécurité et IA', color: C.accent2, hex: HEX.coral, icon: fa.FaShieldHalved },
  suzanne: { name: 'Suzanne', role: 'BI Developer · Data Analyst', color: C.accent3, hex: HEX.teal, icon: fa.FaChartColumn },
  antoine: { name: 'Antoine', role: 'Data Engineer · Scrum Master', color: C.accent4, hex: HEX.indigo, icon: fa.FaDiagramProject },
  equipe: { name: 'Équipe', role: 'Tous', color: C.accent5, hex: 'C9824A', icon: fa.FaUsers },
};

async function icon(Comp, hex, size = 256) {
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(Comp, { color: '#' + hex, size: String(size) }));
  const buf = await sharp(Buffer.from(svg)).png().toBuffer();
  return 'image/png;base64,' + buf.toString('base64');
}

// ---------------------------------------------------------------- layouts
pres.defineSlideMaster({
  title: 'TITRE', background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: 'title', type: 'title', x: 0.6, y: 1.35, w: 8.8, h: 1.2, fontSize: 40, bold: true, color: C.background1, fontFace: THEME.headFontFace, valign: 'bottom', align: 'left' }, text: '' } },
    { placeholder: { options: { name: 'body', type: 'body', x: 0.6, y: 2.6, w: 8.8, h: 0.7, fontSize: 18, color: C.background2, valign: 'top', align: 'left' }, text: '' } },
  ],
});
pres.defineSlideMaster({
  title: 'SECTION', background: { color: C.text1 },
  objects: [
    { placeholder: { options: { name: 'title', type: 'title', x: 2.55, y: 1.85, w: 6.9, h: 0.9, fontSize: 36, bold: true, color: C.background1, fontFace: THEME.headFontFace, valign: 'bottom', align: 'left' }, text: '' } },
    { placeholder: { options: { name: 'body', type: 'body', x: 2.55, y: 2.8, w: 6.9, h: 1.0, fontSize: 18, color: C.background2, valign: 'top', align: 'left' }, text: '' } },
  ],
  slideNumber: { x: 9.2, y: 5.2, w: 0.5, h: 0.3, fontSize: 10, color: C.background2, align: 'right' },
});
pres.defineSlideMaster({
  title: 'CONTENU', background: { color: C.background1 },
  objects: [
    { placeholder: { options: { name: 'title', type: 'title', x: 0.5, y: 0.3, w: 7.3, h: 0.75, fontSize: 28, bold: true, color: C.text1, fontFace: THEME.headFontFace, valign: 'middle', align: 'left', margin: 0 }, text: '' } },
    { text: { text: 'Projet fil rouge · GlobalTech RH · Groupe 6 Ressources humaines', options: { x: 0.5, y: 5.2, w: 6, h: 0.3, fontSize: 10, color: HEX.muted, margin: 0 } } },
  ],
  slideNumber: { x: 9.2, y: 5.2, w: 0.5, h: 0.3, fontSize: 10, color: HEX.muted, align: 'right' },
});

// ---------------------------------------------------------------- briques
function badge(slide, who) {
  const p = TEAM[who];
  slide.addShape(pres.shapes.OVAL, { x: 8.05, y: 0.42, w: 0.5, h: 0.5, fill: { color: p.color }, line: { color: p.color }, objectName: 'Badge présentateur' });
  slide.addText(p.name[0], { x: 8.05, y: 0.42, w: 0.5, h: 0.5, fontSize: 18, bold: true, color: C.background1, align: 'center', valign: 'middle', margin: 0, isTextBox: true });
  slide.addText(p.name, { x: 8.62, y: 0.42, w: 1.1, h: 0.5, fontSize: 14, bold: true, color: C.text1, valign: 'middle', margin: 0, isTextBox: true });
}
function stat(slide, x, y, w, big, small, color, objectName, size = 34) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h: 1.35, rectRadius: 0.1, fill: { color: C.background2 }, line: { color: C.background2 }, objectName });
  slide.addText(big, { x: x + 0.15, y: y + 0.12, w: w - 0.3, h: 0.7, fontSize: size, bold: true, color, fontFace: THEME.headFontFace, margin: 0, isTextBox: true });
  slide.addText(small, { x: x + 0.15, y: y + 0.8, w: w - 0.3, h: 0.45, fontSize: 12, color: C.text1, margin: 0, valign: 'top', isTextBox: true });
}
function card(slide, x, y, w, h, title, body, color, objectName, img, compact = false) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: C.background1 }, line: { color: 'D5E2E4', width: 1 }, shadow: { type: 'outer', color: '0B3C49', opacity: 0.12, blur: 6, offset: 2, angle: 90 }, objectName });
  let tx = x + 0.2;
  if (img && !compact) { slide.addShape(pres.shapes.OVAL, { x: x + 0.2, y: y + 0.2, w: 0.5, h: 0.5, fill: { color }, line: { color } }); slide.addImage({ data: img, x: x + 0.32, y: y + 0.32, w: 0.26, h: 0.26 }); tx = x + 0.85; }
  if (compact) {
    let cx = x + 0.2;
    if (img) {
      slide.addShape(pres.shapes.OVAL, { x: x + 0.15, y: y + 0.1, w: 0.4, h: 0.4, fill: { color }, line: { color } });
      slide.addImage({ data: img, x: x + 0.245, y: y + 0.195, w: 0.21, h: 0.21 });
      cx = x + 0.65;
    }
    slide.addText(title, { x: cx, y: y + 0.1, w: w - (cx - x) - 0.15, h: 0.4, fontSize: 14, bold: true, color: C.text1, valign: 'middle', margin: 0, isTextBox: true });
    slide.addText(body, { x: x + 0.2, y: y + 0.52, w: w - 0.35, h: h - 0.6, fontSize: 11.5, color: C.text1, valign: 'top', margin: 0, isTextBox: true });
    return;
  }
  slide.addText(title, { x: tx, y: y + 0.17, w: w - (tx - x) - 0.15, h: 0.56, fontSize: 15, bold: true, color: C.text1, valign: 'middle', margin: 0, isTextBox: true });
  slide.addText(body, { x: x + 0.2, y: y + 0.82, w: w - 0.4, h: h - 0.95, fontSize: 12, color: C.text1, valign: 'top', margin: 0, isTextBox: true, paraSpaceAfter: 3 });
}
function bullets(items) {
  return items.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < items.length - 1 } }));
}

const MEMBRES = ['hugo', 'alexandre', 'suzanne', 'antoine'];
const AXE = { catAxisLabelColor: HEX.night, catAxisLabelFontSize: 11, catAxisLabelFontFace: '+mn-lt', valAxisLabelColor: HEX.muted,
  valAxisLabelFontSize: 10, valAxisLabelFontFace: '+mn-lt', dataLabelFontFace: '+mn-lt', titleFontFace: '+mn-lt', titleColor: HEX.night,
  titleFontSize: 13, legendFontFace: '+mn-lt', legendFontSize: 11, legendColor: HEX.night };

function section(s, who, titre, sousTitre, ICON) {
  const p = TEAM[who];
  s.addShape(pres.shapes.OVAL, { x: 0.7, y: 1.9, w: 1.5, h: 1.5, fill: { color: p.color }, line: { color: p.color }, objectName: `Médaillon ${p.name}` });
  s.addImage({ data: ICON[who], x: 1.1, y: 2.3, w: 0.7, h: 0.7 });
  s.addText(titre, { placeholder: 'title' });
  s.addText(sousTitre, { placeholder: 'body' });
}
function puces(s, items, x, y, w, h, size = 13) {
  s.addText(bullets(items), { x, y, w, h, fontSize: size, color: C.text1, margin: 0, paraSpaceAfter: 5, valign: 'top', isTextBox: true });
}
function note(s, texte, y = 4.62) {
  s.addText(texte, { x: 0.5, y, w: 9.0, h: 0.45, fontSize: 12, italic: true, color: HEX.muted, margin: 0, valign: 'top', isTextBox: true });
}

(async () => {
  const ICON = {};
  for (const [k, p] of Object.entries(TEAM)) ICON[k] = await icon(p.icon, 'FFFFFF');
  const W = (Comp) => icon(Comp, 'FFFFFF');
  const I = {
    mail: await W(fa.FaEnvelopeOpenText), file: await W(fa.FaFileExcel), bug: await W(fa.FaTriangleExclamation),
    check: await W(fa.FaCircleCheck), lock: await W(fa.FaLock), eye: await W(fa.FaEyeSlash), box: await W(fa.FaBoxArchive),
    db: await W(fa.FaDatabase), bolt: await W(fa.FaBolt), git: await W(fa.FaGithub), cloud: await W(fa.FaCloud), repeat: await W(fa.FaRepeat),
    question: await W(fa.FaCircleQuestion), flag: await W(fa.FaFlagCheckered), list: await W(fa.FaListCheck), road: await W(fa.FaRoad),
    truck: await W(fa.FaTruckRampBox), filter: await W(fa.FaFilter), mortar: await W(fa.FaBlender), taste: await W(fa.FaMagnifyingGlass),
    plate: await W(fa.FaChartColumn), gavel: await W(fa.FaGavel), clock: await W(fa.FaClock), euro: await W(fa.FaEuroSign),
    pause: await W(fa.FaPowerOff), ruler: await W(fa.FaRulerCombined), id: await W(fa.FaIdCard), users: await W(fa.FaUsers),
  };
  let s;

  // ================================================================ Introduction
  pres.addSection({ title: 'Introduction' });
  s = pres.addSlide({ masterName: 'TITRE', sectionTitle: 'Introduction' });
  s.addText('De 15 fichiers RH à une décision Go / No-Go', { placeholder: 'title' });
  s.addText('Projet fil rouge · GlobalTech Industries · Temps 1 à Temps 4 · Groupe 6 RH', { placeholder: 'body' });
  MEMBRES.forEach((k, i) => {
    const p = TEAM[k], x = 0.6 + i * 2.25;
    s.addShape(pres.shapes.OVAL, { x, y: 3.75, w: 0.6, h: 0.6, fill: { color: p.color }, line: { color: p.color }, objectName: `Avatar ${p.name}` });
    s.addImage({ data: ICON[k], x: x + 0.16, y: 3.91, w: 0.28, h: 0.28 });
    s.addText([{ text: p.name, options: { bold: true, breakLine: true, fontSize: 15 } }, { text: p.role, options: { fontSize: 11 } }],
      { x: x + 0.7, y: 3.7, w: 1.5, h: 0.75, color: C.background1, margin: 0, valign: 'middle', isTextBox: true });
  });
  s.addNotes('Antoine — 30 s. Nous allons dérouler la démarche demandée : besoin métier, explication, données, transformations, architecture, coûts, ROI, et notre décision Go / No-Go. Chacun présente la partie qui correspond à son métier.');

  s = pres.addSlide({ masterName: 'CONTENU', sectionTitle: 'Introduction' });
  s.addText('Notre démarche, du besoin à la décision', { placeholder: 'title' });
  badge(s, 'antoine');
  const etapes = [['Besoin', 'Temps 1', 'hugo'], ['Explication', 'Temps 2', 'hugo'], ['Données', '15 sources', 'alexandre'], ['Transformations', 'Bronze → Gold', 'antoine'],
    ['Architecture', 'Temps 3', 'antoine'], ['Coûts', 'Temps 3', 'antoine'], ['ROI et décision', 'Temps 4', 'equipe']];
  etapes.forEach(([t, st, who], i) => {
    const x = 0.5 + i * 1.3, p = TEAM[who];
    s.addShape(pres.shapes.CHEVRON, { x, y: 1.3, w: 1.36, h: 0.75, fill: { color: i % 2 ? C.text1 : C.text2 }, line: { color: C.background1, width: 1 }, objectName: `Étape ${i + 1}` });
    s.addText(String(i + 1), { x: x + 0.3, y: 1.3, w: 0.76, h: 0.75, fontSize: 22, bold: true, color: C.background1, align: 'center', valign: 'middle', margin: 0, fontFace: THEME.headFontFace, isTextBox: true });
    s.addText([{ text: t, options: { bold: true, fontSize: 12, breakLine: true } }, { text: st, options: { fontSize: 10.5, color: HEX.muted } }],
      { x: x + 0.02, y: 2.12, w: 1.26, h: 0.6, color: C.text1, align: 'center', valign: 'top', margin: 0, isTextBox: true });
    s.addShape(pres.shapes.OVAL, { x: x + 0.43, y: 2.8, w: 0.45, h: 0.45, fill: { color: p.color }, line: { color: p.color } });
    s.addImage({ data: ICON[who], x: x + 0.545, y: 2.915, w: 0.22, h: 0.22 });
    s.addText(p.name === 'Équipe' ? 'Tous' : p.name, { x: x + 0.05, y: 3.3, w: 1.2, h: 0.3, fontSize: 11, bold: true, color: C.text1, align: 'center', margin: 0, isTextBox: true });
  });
  card(s, 0.5, 3.8, 9.0, 0.95, 'Ce que nous voulons montrer', '', C.accent1, 'Message', I.flag, true);
  s.addText('À chaque étape : ce que nous avons fait, le choix retenu et pourquoi, et non seulement le résultat final.', { x: 0.7, y: 4.3, w: 8.6, h: 0.4, fontSize: 13, color: C.text1, margin: 0, isTextBox: true });
  s.addNotes('Antoine — 1 min. La consigne : montrer la démarche, pas seulement le résultat. Sept étapes, chacune portée par le métier concerné. Hugo ouvre avec le besoin.');

  s = pres.addSlide({ masterName: 'CONTENU', sectionTitle: 'Introduction' });
  s.addText('La chaîne en 30 secondes', { placeholder: 'title' });
  badge(s, 'antoine');
  const poster = 'image/jpeg;base64,' + fs.readFileSync(POSTER).toString('base64');
  s.addMedia({ type: 'video', path: VIDEO, cover: poster, x: 1.6, y: 1.2, w: 6.8, h: 3.83, objectName: 'Vidéo de la chaîne' });
  s.addNotes('Antoine — 45 s. Lancer la vidéo (clic). Elle montre le parcours complet : 15 fichiers → Bronze → Silver (235 lignes rejetées et tracées) → Gold → 10 contrôles → KPI dans Power BI → alertes Kafka + Flink → l\'équipe. Animation et musique générées par du code. Puis passer la parole à Hugo.');

  // ================================================================ Temps 1
  pres.addSection({ title: 'Temps 1 · Qualification métier' });
  s = pres.addSlide({ masterName: 'SECTION', sectionTitle: 'Temps 1 · Qualification métier' });
  section(s, 'hugo', 'Temps 1 · Qualification métier', 'Quel est le problème, qui décide, en combien de temps, et que veut dire « temps réel » ?', ICON);
  s.addNotes('Hugo — 15 s. Compétence évaluée : analyse du besoin.');

  s = pres.addSlide({ masterName: 'CONTENU', sectionTitle: 'Temps 1 · Qualification métier' });
  s.addText('Un problème de définitions', { placeholder: 'title' });
  badge(s, 'hugo');
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.5, y: 1.25, w: 3.6, h: 3.6, rectRadius: 0.1, fill: { color: C.text1 }, line: { color: C.text1 }, objectName: 'Problème reformulé' });
  s.addText([{ text: 'Le problème, reformulé', options: { bold: true, fontSize: 15, breakLine: true, color: C.accent1 } },
    { text: 'La direction ne peut pas piloter ses RH, parce que chaque pays calcule les mêmes indicateurs à sa façon, à partir de fichiers qui se contredisent.', options: { fontSize: 14, breakLine: true } },
    { text: ' ', options: { fontSize: 8, breakLine: true } },
    { text: '« Aucune autorité n\'est désignée pour arbitrer les définitions » : politique RH du groupe', options: { fontSize: 12, italic: true } }],
    { x: 0.75, y: 1.45, w: 3.15, h: 3.2, color: C.background1, margin: 0, valign: 'top', isTextBox: true, paraSpaceAfter: 6 });
  [['T. Leroy · COMEX', '4 valeurs d\'effectif, de 655 à 800', C.accent1], ['C. Dubois · Sales', 'Turnover à 35, 22 ou 18 % ?', C.accent2],
   ['M. Ruiz · opérations RH', 'Masse salariale RH ≠ Finance', C.accent3], ['E. Schneider · formation', 'Le logiciel dit conforme, l\'audit dit non', C.accent4]]
    .forEach(([t, b, c], i) => {
      const x = 4.35 + (i % 2) * 2.6, y = 1.25 + Math.floor(i / 2) * 1.85;
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: 2.45, h: 1.7, rectRadius: 0.08, fill: { color: C.background2 }, line: { color: C.background2 }, objectName: `Symptôme ${i + 1}` });
      s.addShape(pres.shapes.OVAL, { x: x + 0.15, y: y + 0.15, w: 0.4, h: 0.4, fill: { color: c }, line: { color: c } });
      s.addImage({ data: I.mail, x: x + 0.245, y: y + 0.245, w: 0.21, h: 0.21 });
      s.addText(t, { x: x + 0.65, y: y + 0.12, w: 1.7, h: 0.46, fontSize: 12, bold: true, color: C.text1, margin: 0, valign: 'middle', isTextBox: true });
      s.addText(b, { x: x + 0.15, y: y + 0.7, w: 2.15, h: 0.85, fontSize: 13, color: C.text1, margin: 0, valign: 'top', isTextBox: true });
    });
  s.addNotes('Hugo — 2 min. Les 4 mails du client sont des symptômes du même problème : personne ne définit ce qu\'est un effectif ou un départ, et les fichiers sont incomplets. La politique RH le dit elle-même : aucune autorité n\'arbitre. Cinquième symptôme : la politique impose de contrôler les journées de plus de 12 h, sans procédure.');

  s = pres.addSlide({ masterName: 'CONTENU', sectionTitle: 'Temps 1 · Qualification métier' });
  s.addText('42 questions pour lever les ambiguïtés', { placeholder: 'title' });
  badge(s, 'hugo');
  [['42', 'questions au client, en 6 thèmes', C.accent1], ['14', 'prioritaires (P1)', C.accent1], ['4', 'réponses du client sur la chaîne de données', C.accent3], ['5', 'relances envoyées, en attente', C.accent2]]
    .forEach(([b, t, c], i) => stat(s, 0.5 + i * 2.27, 1.2, 2.1, b, t, c, `Stat questions ${i + 1}`));
  card(s, 0.5, 2.8, 4.4, 2.1, 'Exemples de questions prioritaires', '', C.accent1, 'Carte questions', I.question, true);
  puces(s, ['Quel effectif présenter au COMEX ?', 'Comment ont été calculés 35, 22 et 18 % ?', 'Quelles absences compter ?', 'Jour ou mois en premier dans les dates ?'], 0.7, 3.35, 4.0, 1.5, 12.5);
  card(s, 5.1, 2.8, 4.4, 2.1, 'Les 5 relances en cours', '', C.accent2, 'Carte relances', I.mail, true);
  puces(s, ['Télétravail et maladie de moins de 3 jours', 'Formule et population du turnover', 'Devise de reporting et taux de change', 'Forfait jours ou horaire, calendrier', 'Saisie des départs, tickets de contrats'], 5.3, 3.35, 4.0, 1.5, 12);
  s.addNotes('Hugo — 1 min 30. 42 questions classées en 6 thèmes (métier, données, processus, KPI, sécurité, contraintes), dont 14 prioritaires. Chacune part d\'une anomalie chiffrée de l\'audit et propose une hypothèse de repli. La cliente a répondu sur 4 points de la chaîne de données ; ses réponses ouvrent 5 relances.');

  s = pres.addSlide({ masterName: 'CONTENU', sectionTitle: 'Temps 1 · Qualification métier' });
  s.addText('Des réponses du client aux règles du code', { placeholder: 'title' });
  badge(s, 'hugo');
  const hdr = { bold: true, color: 'FFFFFF', fill: { color: HEX.night }, fontSize: 12 };
  const row = (a, b, c) => [{ text: a, options: { fontSize: 11.5 } }, { text: b, options: { fontSize: 11, fontFace: 'Courier New' } }, { text: c, options: { fontSize: 11.5, bold: true } }];
  s.addTable([
    [{ text: 'Réponse du client', options: hdr }, { text: 'Règle dans le code', options: hdr }, { text: 'Effet mesuré', options: hdr }],
    row('Un départ est signalé par la paie', 'paie_regularisation', '56 paies de régularisation isolées'),
    row('Le télétravail n\'est pas une absence', 'ABSENCES_COMPTEES', 'Télétravail sorti de l\'absentéisme'),
    row('Maladie notifiée au-delà de 3 jours', 'MALADIE_COURTE_JOURS = 3', '45 absences courtes isolées'),
    row('Pas de taux de change', 'CONVERTIR_DEVISES = False', 'Montants laissés en devise locale'),
    row('Turnover : règle générale', 'analyse_turnover', '3,8 % pour le groupe'),
  ], { x: 0.5, y: 1.2, w: 9.0, colW: [3.3, 2.9, 2.8], border: { type: 'solid', color: 'D5E2E4', pt: 1 }, color: HEX.night, fill: { color: 'FFFFFF' }, rowH: 0.48, valign: 'middle', margin: 0.06 });
  note(s, 'Les points en attente sont des réglages de la cellule 0 : on change une valeur, on relance, et le contrôle d\'idempotence montre les KPI qui bougent.', 4.3);
  s.addNotes('Hugo — 1 min 30. Le lien direct entre la réponse de la cliente et le code : chaque règle cite la réponse qui la justifie (document J02 ReponsesClient). Ce qui reste en attente n\'est pas bloquant : c\'est un réglage isolé.');

  s = pres.addSlide({ masterName: 'CONTENU', sectionTitle: 'Temps 1 · Qualification métier' });
  s.addText('Qui décide, et dans quel délai ?', { placeholder: 'title' });
  badge(s, 'hugo');
  const H = { bold: true, color: 'FFFFFF', fill: { color: HEX.night }, fontSize: 12 };
  const r = (a, b, c, d, hl) => [a, b, c, d].map((t, j) => ({ text: t, options: { fontSize: 11.5, bold: j === 3 && hl, color: j === 3 && hl ? HEX.coral : HEX.night } }));
  s.addTable([
    [{ text: 'Décision', options: H }, { text: 'Qui décide', options: H }, { text: 'Rythme', options: H }, { text: 'Délai utile', options: H }],
    r('Effectif à présenter', 'COMEX, sur proposition de la DRH', 'Comité mensuel', 'Quelques jours'),
    r('Turnover et plan de rétention', 'Comité Sales, DRH', 'Mensuel', 'Quelques semaines'),
    r('Masse salariale RH / Finance', 'DRH, Direction financière', 'Clôture de paie', 'Quelques jours'),
    r('Recertifier une formation', 'Responsable formation, sites', 'En continu', 'Au jour près'),
    r('Journée de plus de 12 h', 'Manager de proximité', 'Chaque jour', 'Dans la journée', true),
    r('Arbitrer une définition', 'À désigner : DRH groupe', 'Trimestriel', 'Avant publication'),
  ], { x: 0.5, y: 1.2, w: 9.0, colW: [2.6, 2.75, 1.65, 2.0], border: { type: 'solid', color: 'D5E2E4', pt: 1 }, color: HEX.night, fill: { color: 'FFFFFF' }, rowH: 0.43, valign: 'middle', margin: 0.06 });
  note(s, '5 décisions sur 6 se prennent en jours ou en semaines. La plus urgente n\'est pas technique : désigner qui arbitre les définitions.', 4.4);
  s.addNotes('Hugo — 2 min. Lire la dernière colonne : seule la journée de plus de 12 h se joue dans la journée. Tout le reste se décide au rythme d\'un comité ou d\'une clôture. Et sans arbitre, aucun chiffre n\'est défendable, même calculé à la seconde.');

  s = pres.addSlide({ masterName: 'CONTENU', sectionTitle: 'Temps 1 · Qualification métier' });
  s.addText('Temps réel = à temps pour agir', { placeholder: 'title' });
  badge(s, 'hugo');
  const echelle = [['Mensuel', 'Effectif · turnover · masse salariale', C.accent3], ['Hebdomadaire', 'Absentéisme · télétravail · recrutement', C.accent3],
    ['Quotidien', 'Conformité des formations', C.accent3], ['Dans la journée', 'Journée de plus de 12 h', C.accent2]];
  s.addShape(pres.shapes.LINE, { x: 0.7, y: 2.0, w: 8.6, h: 0, line: { color: HEX.night, width: 2, endArrowType: 'triangle' } });
  s.addText('fraîcheur nécessaire', { x: 7.3, y: 1.62, w: 2.0, h: 0.3, fontSize: 11, italic: true, color: HEX.muted, align: 'right', margin: 0, isTextBox: true });
  echelle.forEach(([t, b, c], i) => {
    const x = 0.6 + i * 2.25;
    s.addShape(pres.shapes.OVAL, { x: x + 0.85, y: 1.85, w: 0.3, h: 0.3, fill: { color: c }, line: { color: C.background1, width: 2 } });
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 2.35, w: 2.05, h: 1.25, rectRadius: 0.08, fill: { color: C.background2 }, line: { color: c, width: 1.5 }, objectName: `Fraîcheur ${t}` });
    s.addText([{ text: t, options: { bold: true, fontSize: 14, breakLine: true, color: c } }, { text: b, options: { fontSize: 12, color: HEX.night } }],
      { x: x + 0.12, y: 2.42, w: 1.82, h: 1.1, margin: 0, valign: 'top', isTextBox: true });
  });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.5, y: 3.85, w: 9.0, h: 1.0, rectRadius: 0.08, fill: { color: C.text1 }, line: { color: C.text1 }, objectName: 'Conclusion Temps 1' });
  s.addText([{ text: 'Conclusion : ', options: { bold: true, color: C.accent1 } },
    { text: 'une chaîne quotidienne couvre presque tout. Le temps réel ne se justifie que pour les 12 h, et seulement s\'il prévient avant la 12ᵉ heure.' }],
    { x: 0.75, y: 3.9, w: 8.5, h: 0.9, fontSize: 14, color: C.background1, margin: 0, valign: 'middle', isTextBox: true });
  s.addNotes('Hugo — 2 min. Pour les RH, le temps réel n\'est pas la seconde : c\'est le moment où l\'on peut encore agir. Cette conclusion prépare la recommandation du Temps 4.');

  // ================================================================ Temps 2
  pres.addSection({ title: 'Temps 2 · Explication fonctionnelle' });
  s = pres.addSlide({ masterName: 'SECTION', sectionTitle: 'Temps 2 · Explication fonctionnelle' });
  section(s, 'suzanne', 'Temps 2 · Expliquer sans jargon', 'Ce que nous dirions au directeur des ressources humaines', ICON);
  s.addNotes('Hugo et Suzanne — 15 s. Compétence évaluée : vulgarisation. Aucun mot technique dans les deux slides suivantes.');

  s = pres.addSlide({ masterName: 'CONTENU', sectionTitle: 'Temps 2 · Explication fonctionnelle' });
  s.addText('Une cuisine centrale pour vos données', { placeholder: 'title' });
  badge(s, 'hugo');
  [['Réception', 'Chaque fichier est gardé tel quel, avec son étiquette', I.truck], ['Tri', 'Ce qui est abîmé est mis de côté et noté, jamais jeté', I.filter],
   ['Préparation', 'La même recette pour tous les pays', I.mortar], ['Contrôle', '10 vérifications avant de servir', I.taste], ['Service', 'Le tableau de bord, prêt chaque matin', I.plate]]
    .forEach(([t, b, img], i) => {
      const x = 0.5 + i * 1.83;
      s.addShape(pres.shapes.OVAL, { x: x + 0.47, y: 1.3, w: 0.75, h: 0.75, fill: { color: C.accent3 }, line: { color: C.accent3 } });
      s.addImage({ data: img, x: x + 0.66, y: 1.49, w: 0.37, h: 0.37 });
      if (i < 4) s.addShape(pres.shapes.LINE, { x: x + 1.32, y: 1.675, w: 0.55, h: 0, line: { color: HEX.teal, width: 2, endArrowType: 'triangle' } });
      s.addText(t, { x, y: 2.15, w: 1.7, h: 0.35, fontSize: 15, bold: true, color: C.text1, align: 'center', margin: 0, isTextBox: true });
      s.addText(b, { x, y: 2.5, w: 1.7, h: 0.9, fontSize: 12, color: C.text1, align: 'center', margin: 0, valign: 'top', isTextBox: true });
    });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.5, y: 3.6, w: 9.0, h: 1.25, rectRadius: 0.08, fill: { color: C.background2 }, line: { color: C.background2 }, objectName: 'Message Temps 2' });
  s.addText([{ text: 'Aujourd\'hui ', options: { bold: true } }, { text: 'chaque pays cuisine chez lui, avec sa recette : les plats ne se ressemblent pas.', options: { breakLine: true } },
    { text: 'Demain ', options: { bold: true, color: HEX.teal } }, { text: 'un circuit automatique fait les mêmes étapes chaque matin : un seul chiffre, toujours calculé de la même façon.' }],
    { x: 0.75, y: 3.65, w: 8.5, h: 1.15, fontSize: 14, color: C.text1, margin: 0, valign: 'middle', isTextBox: true, paraSpaceAfter: 4 });
  s.addNotes('Hugo — 2 min. L\'image de la cuisine centrale : réception (on garde chaque livraison avec son étiquette), tri (ce qui est abîmé est noté sur un registre, jamais jeté), préparation (une seule recette), contrôle qualité (on goûte avant de servir), service (le tableau de bord chaque matin).');

  s = pres.addSlide({ masterName: 'CONTENU', sectionTitle: 'Temps 2 · Explication fonctionnelle' });
  s.addText('Ce qui change concrètement pour vous', { placeholder: 'title' });
  badge(s, 'suzanne');
  s.addText('Aujourd\'hui', { x: 2.5, y: 1.15, w: 3.3, h: 0.4, fontSize: 15, bold: true, color: HEX.coral, margin: 0, isTextBox: true });
  s.addText('Demain', { x: 6.2, y: 1.15, w: 3.3, h: 0.4, fontSize: 15, bold: true, color: HEX.teal, margin: 0, isTextBox: true });
  [['COMEX', '4 effectifs, de 655 à 800', '721 présents, une définition écrite'], ['Comité Sales', 'Turnover à 35, 22 ou 18 %', '4,8 % avec sa formule'],
   ['Formation', 'Le logiciel et l\'audit se contredisent', '136 non-conformes, règle documentée'], ['Équipe RH', '≈ 4 jours par mois de copier-coller', 'Une demi-journée de vérification']]
    .forEach(([qui, avant, apres], i) => {
      const y = 1.6 + i * 0.78;
      s.addText(qui, { x: 0.5, y, w: 1.85, h: 0.65, fontSize: 13, bold: true, color: C.background1, fill: { color: C.text1 }, align: 'center', valign: 'middle', margin: 0.04, isTextBox: true });
      s.addText(avant, { x: 2.5, y, w: 3.3, h: 0.65, fontSize: 13, color: C.text1, fill: { color: 'FBE9E4' }, valign: 'middle', margin: 0.1, isTextBox: true });
      s.addShape(pres.shapes.LINE, { x: 5.85, y: y + 0.325, w: 0.3, h: 0, line: { color: HEX.night, width: 1.5, endArrowType: 'triangle' } });
      s.addText(apres, { x: 6.2, y, w: 3.3, h: 0.65, fontSize: 13, bold: true, color: C.text1, fill: { color: 'E3F3F1' }, valign: 'middle', margin: 0.1, isTextBox: true });
    });
  note(s, 'Ce qui ne change pas : le circuit montre les erreurs des fichiers, il ne les corrige pas en silence, et aucune décision individuelle n\'est automatisée.', 4.75);
  s.addNotes('Suzanne — 2 min. Un exemple par décideur du Temps 1. Insister : on ne remplace pas leur jugement, on leur donne un chiffre unique et expliqué. Ce qu\'on leur demande en retour : désigner un arbitre, valider les règles, nous dire le temps passé aujourd\'hui.');

  // ================================================================ Données et transformations
  pres.addSection({ title: 'Données et transformations' });
  s = pres.addSlide({ masterName: 'SECTION', sectionTitle: 'Données et transformations' });
  section(s, 'alexandre', 'Données et transformations', 'Ce que nous avons reçu, nettoyé, transformé et contrôlé dans le Data Lake', ICON);
  s.addNotes('Alexandre — 15 s. Compte rendu de la mise en place des données (document J05 CompteRenduDataLake).');

  s = pres.addSlide({ masterName: 'CONTENU', sectionTitle: 'Données et transformations' });
  s.addText('15 sources, 142 anomalies mesurées', { placeholder: 'title' });
  badge(s, 'alexandre');
  stat(s, 0.5, 1.2, 2.1, '15 / 15', 'sources chargées, empreinte SHA-256', C.accent3, 'Stat sources', 28);
  stat(s, 0.5, 2.7, 2.1, '7 200', 'lignes de données (9 fichiers × 800)', C.accent4, 'Stat lignes', 28);
  s.addChart(pres.charts.BAR, [{ name: 'Anomalies', labels: ['Haute', 'Moyenne', 'Basse'], values: [41, 65, 36] }], {
    x: 2.9, y: 1.15, w: 3.4, h: 2.95, barDir: 'col', chartColors: [HEX.coral, HEX.amber, HEX.grey], showValue: true, dataLabelPosition: 'outEnd', dataLabelFontSize: 12,
    dataLabelColor: HEX.night, showTitle: true, title: '142 anomalies par criticité', valAxisHidden: true, valGridLine: { style: 'none' }, catGridLine: { style: 'none' }, showLegend: false, ...AXE,
  });
  card(s, 6.55, 1.2, 2.95, 2.9, 'Les plus graves', '', C.accent2, 'Anomalies graves', I.bug);
  puces(s, ['10 salariés effacés du référentiel', '22 identifiants écrasés dans la paie', '215 dates de pointage ambiguës', 'Référentiel et organigramme divergent sur 682 départements'], 6.75, 2.0, 2.6, 2.0, 12);
  note(s, 'Rien n\'est corrigé à la réception : les 15 fichiers restent intacts, chaque ligne garde son fichier et son numéro d\'origine.', 4.35);
  s.addNotes('Alexandre — 1 min 30. Les 15 sources sont chargées sans modification en Bronze, avec leur empreinte. L\'audit du jalon 1 a mesuré 142 anomalies, dont 41 hautes. Citer les 4 plus graves.');

  s = pres.addSlide({ masterName: 'CONTENU', sectionTitle: 'Données et transformations' });
  s.addText('Nettoyer sans rien perdre', { placeholder: 'title' });
  badge(s, 'alexandre');
  s.addChart(pres.charts.BAR, [{ name: 'Lignes rejetées', labels: ['Doublons de salariés', 'Absences : fin avant début', 'Dates de pointage ambiguës'], values: [10, 10, 215] }], {
    x: 0.4, y: 1.15, w: 4.9, h: 2.9, barDir: 'bar', chartColors: [HEX.coral], showValue: true, dataLabelPosition: 'outEnd', dataLabelFontSize: 12, dataLabelColor: HEX.night,
    showTitle: true, title: '235 lignes rejetées, toutes tracées', valAxisHidden: true, valGridLine: { style: 'none' }, catGridLine: { style: 'none' }, showLegend: false, ...AXE,
  });
  [['10 salariés reconstitués', 'depuis l\'organigramme', I.id], ['9 salaires négatifs', 'corrigés, avec un drapeau', I.check], ['Paie individuelle', 'isolée, groupes < 5 masqués', I.lock]]
    .forEach(([t, b, img], i) => card(s, 5.6, 1.15 + i * 1.0, 3.9, 0.88, t, b, C.accent2, `Correction ${i + 1}`, img, true));
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.5, y: 4.2, w: 9.0, h: 0.7, rectRadius: 0.08, fill: { color: C.text1 }, line: { color: C.text1 }, objectName: 'Contrôles' });
  s.addText([{ text: '10 / 10 contrôles OK', options: { bold: true, color: C.accent1 } }, { text: ' à chaque exécution · KPI identiques d\'une exécution à l\'autre (idempotence)' }],
    { x: 0.75, y: 4.2, w: 8.5, h: 0.7, fontSize: 14, color: C.background1, margin: 0, valign: 'middle', isTextBox: true });
  s.addNotes('Alexandre — 2 min. Chaque ligne écartée part dans la table rejets avec son motif : on peut la montrer au client. Les corrections gardent un drapeau. 10 requêtes SQL vérifient à chaque exécution que rien ne se perd entre les couches, et que relancer redonne les mêmes KPI.');

  s = pres.addSlide({ masterName: 'CONTENU', sectionTitle: 'Données et transformations' });
  s.addText('Chaque couche a un objectif', { placeholder: 'title' });
  badge(s, 'antoine');
  [['Bronze', 'Copie fidèle, tout en texte, avec provenance', 'Traçabilité', 'C9824A'], ['Silver', 'Typage, dédoublonnage, règles du client, rejets', 'Fiabilité', '6B7B86'],
   ['Gold', 'Schéma en étoile, agrégats masqués sous 5', 'Analyse', 'D4A017'], ['Power BI', '17 mesures DAX, 6 pages, dont une page de vérification', 'Décision', HEX.teal]]
    .forEach(([t, b, obj, col], i) => {
      const x = 0.5 + i * 2.3;
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.25, w: 2.1, h: 2.45, rectRadius: 0.08, fill: { color: C.background2 }, line: { color: col, width: 2 }, objectName: `Couche ${t}` });
      s.addText(t, { x, y: 1.3, w: 2.1, h: 0.55, fontSize: 18, bold: true, color: col, align: 'center', valign: 'middle', margin: 0, fontFace: THEME.headFontFace, isTextBox: true });
      s.addText(b, { x: x + 0.15, y: 1.9, w: 1.8, h: 1.05, fontSize: 12.5, color: C.text1, align: 'center', valign: 'top', margin: 0, isTextBox: true });
      s.addText(obj, { x: x + 0.25, y: 3.1, w: 1.6, h: 0.42, fontSize: 13, bold: true, color: C.background1, fill: { color: col }, align: 'center', valign: 'middle', margin: 0, isTextBox: true });
      if (i < 3) s.addShape(pres.shapes.LINE, { x: x + 2.1, y: 2.47, w: 0.2, h: 0, line: { color: HEX.night, width: 2, endArrowType: 'triangle' } });
    });
  card(s, 0.5, 3.95, 9.0, 0.95, '6 notebooks Spark, 1 min 51 s pour toute la chaîne', '', C.accent4, 'Notebooks', I.db, true);
  s.addText('Même code dans Fabric, Colab et en local · versionné sur GitHub · chaque notebook mesure son propre coût', { x: 0.7, y: 4.45, w: 8.6, h: 0.4, fontSize: 12.5, color: C.text1, margin: 0, isTextBox: true });
  s.addNotes('Antoine — 2 min. Chaque couche a un objectif : Bronze la traçabilité, Silver la fiabilité, Gold l\'analyse, Power BI la décision. Tout tourne en 1 min 51 s, et le même code passe de Colab à Fabric sans réécriture.');

  s = pres.addSlide({ masterName: 'CONTENU', sectionTitle: 'Données et transformations' });
  s.addText('16 KPI, identiques dans Spark et Power BI', { placeholder: 'title' });
  badge(s, 'suzanne');
  [['721', 'salariés présents au 31/12/2025', C.accent1], ['3,8 %', 'turnover du groupe (formule générale)', C.accent2], ['0,62 %', 'taux d\'absentéisme', C.accent3], ['31 %', 'conformité des formations', C.accent4],
   ['306', 'postes ouverts', C.accent1], ['82 j', 'délai moyen de recrutement', C.accent2], ['49 %', 'des pointages en télétravail', C.accent3], ['−47', 'eNPS du groupe', C.accent4]]
    .forEach(([b, t, c], i) => stat(s, 0.5 + (i % 4) * 2.27, 1.2 + Math.floor(i / 4) * 1.5, 2.1, b, t, c, `KPI ${i + 1}`, 30));
  note(s, 'Vérifié le 02/12/2026 : sur la page « Vérification » du rapport, chaque mesure DAX égale la valeur calculée par Spark.', 4.3);
  s.addNotes('Suzanne — 2 min. Les KPI clés. 35 % de turnover Sales devient 4,8 % avec la formule générale ; 22 % et 18 % comptent des départs de toutes les années. La page Vérification du rapport compare chaque mesure Power BI à la référence Spark.');

  s = pres.addSlide({ masterName: 'CONTENU', sectionTitle: 'Données et transformations' });
  s.addText('35, 22 et 18 % : d\'où viennent-ils ?', { placeholder: 'title' });
  badge(s, 'suzanne');
  s.addChart(pres.charts.BAR, [
    { name: 'Chiffre annoncé', labels: ['Comité Sales', 'Fichier RH', 'Finance'], values: [35, 22, 18] },
    { name: 'Notre calcul le plus proche', labels: ['Comité Sales', 'Fichier RH', 'Finance'], values: [4.8, 20.5, 17.7] },
  ], { x: 0.4, y: 1.15, w: 5.3, h: 3.7, barDir: 'col', barGrouping: 'clustered', chartColors: [HEX.grey, HEX.teal], showValue: true, dataLabelPosition: 'outEnd', dataLabelFontSize: 12,
    dataLabelColor: HEX.night, dataLabelFormatCode: '0.0" %"', showLegend: true, legendPos: 'b', valAxisHidden: true, valGridLine: { style: 'none' }, catGridLine: { style: 'none' }, ...AXE });
  card(s, 5.95, 1.2, 3.55, 1.17, 'Formule correcte : 4,8 %', '((entrées + sorties) / 2) / effectif début, pour les Sales.', C.accent3, 'Explication 1', null, true);
  card(s, 5.95, 2.47, 3.55, 1.17, '≈ 22 % : toutes les sorties', 'Sorties de toutes les années, pas seulement 2025 : 20,5 %.', C.accent2, 'Explication 2', null, true);
  card(s, 5.95, 3.74, 3.55, 1.17, '≈ 18 % : inactifs / actifs', 'Un stock, pas un flux, selon l\'organigramme : 17,7 %.', C.accent2, 'Explication 3', null, true);
  s.addNotes('Suzanne — 2 min. La cliente a demandé d\'appliquer la règle générale et de chercher les anomalies. Aucune formule correcte ne retrouve ces chiffres. 22 % et 18 % s\'approchent de deux erreurs : compter toutes les sorties de l\'historique, ou diviser le stock d\'inactifs par les actifs. La population change aussi selon le fichier : 90 personnes en Sales dans le référentiel, 112 dans l\'organigramme. Personne ne retrouve 35 % : il faut la méthode du comité Sales.');

  s = pres.addSlide({ masterName: 'CONTENU', sectionTitle: 'Données et transformations' });
  s.addText('Le tableau de bord Power BI', { placeholder: 'title' });
  badge(s, 'suzanne');
  const cx = 3.35, cy = 3.2;
  const nodeS = (x, y, label, fill, fg, name) => {
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: x - 0.85, y: y - 0.25, w: 1.7, h: 0.5, rectRadius: 0.08, fill: { color: fill }, line: { color: fill }, objectName: name });
    s.addText(label, { x: x - 0.85, y: y - 0.25, w: 1.7, h: 0.5, fontSize: 11, bold: true, color: fg, align: 'center', valign: 'middle', margin: 0, isTextBox: true });
  };
  const sat = [['dim_pays', -1.85, -1.15], ['dim_departement', 1.85, -1.15], ['dim_date', -1.95, 0.15], ['fait_absences', 1.95, 0.15], ['fait_formations', -1.6, 1.4], ['fait_pointages', 1.6, 1.4], ['fait_recrutement', 0, -1.65]];
  sat.forEach(([n, dx, dy]) => s.addShape(pres.shapes.LINE, { x: Math.min(cx, cx + dx), y: Math.min(cy, cy + dy), w: Math.abs(dx), h: Math.abs(dy), flipH: dx < 0 !== dy < 0, line: { color: HEX.amber, width: 2 } }));
  sat.forEach(([n, dx, dy]) => nodeS(cx + dx, cy + dy, n, n.startsWith('dim') ? 'FFF3D1' : 'E8F1F2', HEX.night, `Table ${n}`));
  nodeS(cx, cy, 'dim_salarie', HEX.amber, HEX.night, 'Table dim_salarie');
  [['14', 'relations'], ['17', 'mesures DAX'], ['16 / 16', 'KPI identiques Spark ↔ Power BI']].forEach(([big, t], i) => {
    const y = 1.15 + i * 1.2;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 6.4, y, w: 3.1, h: 1.05, rectRadius: 0.1, fill: { color: C.background2 }, line: { color: C.background2 }, objectName: `Stat modèle ${i + 1}` });
    s.addText(big, { x: 6.55, y: y + 0.08, w: 2.8, h: 0.55, fontSize: 26, bold: true, color: C.accent3, fontFace: THEME.headFontFace, margin: 0, valign: 'middle', isTextBox: true });
    s.addText(t, { x: 6.55, y: y + 0.63, w: 2.8, h: 0.35, fontSize: 12, color: C.text1, margin: 0, valign: 'top', isTextBox: true });
  });
  s.addNotes('Suzanne — 2 min. Le schéma en étoile : dim_salarie au centre, les dimensions et les faits autour. Le projet Power BI est généré automatiquement : 18 tables, 14 relations, 17 mesures et 6 pages (vérification, exécutive, opérationnelle, détaillée, qualité, FinOps). La page Vérification compare chaque mesure à la valeur calculée par Spark. Vérifié le 02/12/2026 : les 16 KPI sont identiques.');

  s = pres.addSlide({ masterName: 'CONTENU', sectionTitle: 'Données et transformations' });
  s.addText('La preuve, dans Power BI', { placeholder: 'title' });
  badge(s, 'suzanne');
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.5, y: 1.15, w: 9.0, h: 2.7, rectRadius: 0.06, fill: { color: 'FFFFFF' }, line: { color: 'D5E2E4', width: 1 }, objectName: 'Cadre capture' });
  s.addImage({ path: MEDIAS + '/capture_verification.png', x: 0.83, y: 1.22, w: 8.34, h: 2.6, altText: 'Page Vérification du rapport Power BI : mesures DAX à gauche, valeurs Spark à droite', objectName: 'Capture Vérification' });
  [['Généré par du code', 'Projet reproductible : 14 relations, 17 mesures DAX', I.git],
   ['6 pages, filtre Pays', 'Synchronisé entre les pages de synthèse', I.list],
   ['Règles du client', 'Aucune addition entre devises, groupes < 5 masqués', I.lock]]
    .forEach(([t, b, img], i) => card(s, 0.5 + i * 3.05, 3.98, 2.85, 1.02, t, b, C.accent3, `Preuve ${i + 1}`, img, true));
  s.addNotes('Suzanne — 1 min 30. Capture réelle de notre rapport : à gauche les mesures DAX, à droite les valeurs calculées par Spark. Les deux colonnes sont identiques. Le projet Power BI est généré par un script, donc reproductible ; un filtre Pays synchronisé filtre les pages ; la masse salariale est affichée par devise, sans jamais additionner des devises différentes. [Option : démo en direct de la page Vérification et du filtre Pays.]');

  // ================================================================ Temps 3
  pres.addSection({ title: 'Temps 3 · Solution et coûts' });
  s = pres.addSlide({ masterName: 'SECTION', sectionTitle: 'Temps 3 · Solution et coûts' });
  section(s, 'antoine', 'Temps 3 · Solution et coûts', 'L\'architecture retenue, ses justifications, et ce qu\'elle coûte : mesuré, pas estimé', ICON);
  s.addNotes('Antoine — 15 s. Compétences évaluées : architecture et FinOps.');

  s = pres.addSlide({ masterName: 'CONTENU', sectionTitle: 'Temps 3 · Solution et coûts' });
  s.addText('Une architecture à deux vitesses', { placeholder: 'title' });
  badge(s, 'antoine');
  const lane = (y, label, color, steps, legende) => {
    s.addText(label, { x: 0.5, y, w: 1.55, h: 0.85, fontSize: 13, bold: true, color: C.background1, fill: { color }, align: 'center', valign: 'middle', margin: 0.05, isTextBox: true });
    steps.forEach((st, i) => {
      const x = 2.25 + i * 1.85;
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: 1.6, h: 0.85, rectRadius: 0.08, fill: { color: C.background2 }, line: { color }, objectName: `Étape ${st[0]}` });
      s.addText([{ text: st[0], options: { bold: true, breakLine: true, fontSize: 13 } }, { text: st[1], options: { fontSize: 10.5 } }], { x: x + 0.05, y, w: 1.5, h: 0.85, color: C.text1, align: 'center', valign: 'middle', margin: 0, isTextBox: true });
      if (i < steps.length - 1) s.addShape(pres.shapes.LINE, { x: x + 1.6, y: y + 0.425, w: 0.25, h: 0, line: { color, width: 2, endArrowType: 'triangle' } });
    });
    s.addText(legende, { x: 2.25, y: y + 0.9, w: 7.25, h: 0.3, fontSize: 11, italic: true, color: HEX.muted, margin: 0, isTextBox: true });
  };
  lane(1.15, 'Batch\nchaque jour', C.accent3, [['Data Lake', 'OneLake (« HDFS »)'], ['Spark', 'Bronze → Gold'], ['SQL', 'point d\'accès (« Hive »)'], ['Power BI', 'KPI officiels']], 'La référence : complète, contrôlée, reproductible. Couvre 4 besoins sur 5 du Temps 1');
  lane(2.6, 'Vitesse\nen continu', C.accent2, [['Badge', 'pointage'], ['Kafka', 'file d\'attente'], ['Flink', 'règle des 12 h'], ['Alerte', 'manager, RH']], 'Le seul besoin « dans la journée » : prototype testé, 800 badges, 20 alertes');
  card(s, 0.5, 4.0, 9.0, 0.9, 'Pourquoi pas tout en temps réel ?', '', C.accent1, 'Choix batch', I.question, true);
  s.addText('Le batch applique toutes les règles et corrige la vitesse : 215 dates ambiguës lui échappent.', { x: 0.7, y: 4.45, w: 8.6, h: 0.4, fontSize: 12.5, color: C.text1, margin: 0, isTextBox: true });
  s.addNotes('Antoine — 2 min. Kafka, Flink, Data Lake, Spark, Power BI : chaque brique du cours a un rôle. Le batch fait foi ; la vitesse ne sert qu\'à la règle des 12 h, le seul besoin intra-journée identifié au Temps 1.');

  s = pres.addSlide({ masterName: 'CONTENU', sectionTitle: 'Temps 3 · Solution et coûts' });
  s.addText('Des coûts mesurés à chaque exécution', { placeholder: 'title' });
  badge(s, 'antoine');
  s.addChart(pres.charts.DOUGHNUT, [{ name: 'Coût mensuel', labels: ['Licences Power BI', 'Temps réel (VM)', 'Batch Fabric'], values: [60.2, 26.13, 6.81] }], {
    x: 0.4, y: 1.1, w: 4.6, h: 3.4, holeSize: 55, chartColors: [HEX.indigo, HEX.coral, HEX.teal, HEX.grey], showPercent: true, showValue: false, showLegend: true, legendPos: 'b',
    dataLabelColor: 'FFFFFF', dataLabelFontSize: 11, showTitle: true, title: 'Solution complète : 93 € par mois', ...AXE,
  });
  stat(s, 5.3, 1.2, 2.0, '0,01 €', 'une chaîne complète sur Fabric', C.accent3, 'Stat coût chaîne', 28);
  stat(s, 7.45, 1.2, 2.05, '1,5 Go', 'RAM de Kafka + Flink, mesurée', C.accent2, 'Stat RAM', 28);
  card(s, 5.3, 2.75, 4.2, 1.75, 'Comment on mesure', '', C.accent4, 'Mesure', I.ruler, true);
  puces(s, ['sparkMeasure (CERN, open source) dans chaque notebook', 'docker stats pour Kafka et Flink', 'Coûts au format standard FOCUS'], 5.5, 3.25, 3.9, 1.2, 12);
  note(s, 'Stockage : moins d\'un centime par mois. Prix publics sourcés (déc. 2026) ; durées et consommation mesurées.', 4.62);
  s.addNotes('Antoine — 2 min. On ne devine pas les coûts : chaque notebook se chronomètre avec sparkMeasure, et un script mesure Kafka et Flink. nb_06_finops convertit en euros avec une grille de prix sourcée. Premier constat : 65 % du coût, ce sont les licences.');

  s = pres.addSlide({ masterName: 'CONTENU', sectionTitle: 'Temps 3 · Solution et coûts' });
  s.addText('Trois leviers FinOps', { placeholder: 'title' });
  badge(s, 'antoine');
  [['−97 %', 'Éteindre la capacité Fabric hors de la fenêtre d\'1 h par jour', '226 € → 7 € par mois', I.pause, C.accent3, HEX.teal],
   ['−50 %', 'Dimensionner la VM du temps réel sur la mesure', '8 Go au jugé → 4 Go mesurés', I.ruler, C.accent2, HEX.coral],
   ['90 %', 'Part des licences Power BI dans la version simple', 'Le levier : le nombre de lecteurs', I.users, C.accent4, HEX.indigo]]
    .forEach(([b, t, d, img, c, hex], i) => {
      const x = 0.5 + i * 3.05;
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.25, w: 2.85, h: 3.2, rectRadius: 0.1, fill: { color: C.background2 }, line: { color: C.background2 }, objectName: `Levier ${i + 1}` });
      s.addShape(pres.shapes.OVAL, { x: x + 0.2, y: 1.45, w: 0.55, h: 0.55, fill: { color: c }, line: { color: c } });
      s.addImage({ data: img, x: x + 0.33, y: 1.58, w: 0.29, h: 0.29 });
      s.addText(b, { x: x + 0.2, y: 2.1, w: 2.45, h: 0.75, fontSize: 40, bold: true, color: c, fontFace: THEME.headFontFace, margin: 0, isTextBox: true });
      s.addText(t, { x: x + 0.2, y: 2.9, w: 2.45, h: 0.85, fontSize: 13, color: C.text1, margin: 0, valign: 'top', isTextBox: true });
      s.addText(d, { x: x + 0.2, y: 3.8, w: 2.45, h: 0.5, fontSize: 12, bold: true, color: hex, margin: 0, valign: 'top', isTextBox: true });
    });
  note(s, 'Spark n\'utilise que 5 % des cœurs sur nos 800 lignes : choix assumé, pour tenir la volumétrie réelle sans réécrire la chaîne.', 4.6);
  s.addNotes('Antoine — 2 min. Informer, optimiser, opérer : la démarche de la FinOps Foundation. Les trois leviers sont chiffrés par nos mesures. La conclusion FinOps : le calcul est presque gratuit, ce sont les licences et le temps humain qui coûtent.');

  s = pres.addSlide({ masterName: 'CONTENU', sectionTitle: 'Temps 3 · Solution et coûts' });
  s.addText('Colab pour construire, Fabric ensuite', { placeholder: 'title' });
  badge(s, 'antoine');
  const ok = (t) => ({ text: t, options: { fontSize: 11.5, color: HEX.teal, bold: true } });
  const ko = (t) => ({ text: t, options: { fontSize: 11.5, color: HEX.coral } });
  const nn = (t) => ({ text: t, options: { fontSize: 11.5, bold: true } });
  s.addTable([
    [{ text: 'Critère', options: H }, { text: 'Google Colab', options: H }, { text: 'Microsoft Fabric', options: H }, { text: 'Poste local + Docker', options: H }],
    [nn('Coût pour l\'équipe'), ok('0 €'), nn('≈ 7 € / mois'), ok('0 €')],
    [nn('Installation'), ok('Aucune'), ok('Aucune'), ko('Java, Python, Docker')],
    [nn('Partage dans l\'équipe'), ok('Drive commun'), ok('Espace de travail'), ko('Chacun sa machine')],
    [nn('Données RH réelles (RGPD)'), ko('Comptes personnels'), ok('Tenant de l\'entreprise'), ko('Non')],
    [nn('Temps réel'), ko('Non'), ok('Eventstream'), ok('Kafka + Flink')],
  ], { x: 0.5, y: 1.15, w: 9.0, colW: [2.4, 2.2, 2.2, 2.2], border: { type: 'solid', color: 'D5E2E4', pt: 1 }, color: HEX.night, fill: { color: 'FFFFFF' }, rowH: 0.4, valign: 'middle', margin: 0.06 });
  [['Le même code partout', 'La cellule 0 détecte l\'environnement : aucune réécriture', I.cloud], ['Versionné sur GitHub', 'Le travail perdu ne peut plus l\'être', I.git], ['Idempotent', 'Corriger une erreur = relancer : 0,01 €', I.repeat]]
    .forEach(([t, b, img], i) => card(s, 0.5 + i * 3.05, 3.65, 2.85, 1.2, t, b, C.accent4, `Collaboration ${i + 1}`, img, true));
  s.addNotes('Antoine — 2 min. Colab : gratuit, sans installation, partagé par le Drive, c\'est notre atelier. Mais pas pour des données RH réelles : comptes personnels, pas de garantie. Fabric est la cible. La collaboration et l\'idempotence sont aussi des leviers de coût : notre travail perdu se reconstruit en 2 minutes.');

  // ================================================================ Temps 4
  pres.addSection({ title: 'Temps 4 · Go / No-Go' });
  s = pres.addSlide({ masterName: 'SECTION', sectionTitle: 'Temps 4 · Go / No-Go' });
  section(s, 'equipe', 'Temps 4 · Go / No-Go et ROI', 'Trois scénarios chiffrés, et notre recommandation au PDG', ICON);
  s.addNotes('Toute l\'équipe — 15 s. Compétence évaluée : valeur métier.');

  s = pres.addSlide({ masterName: 'CONTENU', sectionTitle: 'Temps 4 · Go / No-Go' });
  s.addText('Trois scénarios sur trois ans', { placeholder: 'title' });
  badge(s, 'hugo');
  s.addChart(pres.charts.LINE, [
    { name: '1. Ne rien faire', labels: ['0', '6', '12', '18', '24', '30', '36'], values: [0, 10800, 21600, 32400, 43200, 54000, 64800] },
    { name: '2. Version simple', labels: ['0', '6', '12', '18', '24', '30', '36'], values: [9000, 10752, 12504, 14256, 16008, 17760, 19512] },
    { name: '3. Solution complète', labels: ['0', '6', '12', '18', '24', '30', '36'], values: [15750, 17659, 19568, 21477, 23386, 25294, 27203] },
  ], { x: 0.4, y: 1.1, w: 5.4, h: 3.5, chartColors: [HEX.coral, HEX.teal, HEX.amber], lineSize: 3, lineDataSymbol: 'none', showLegend: true, legendPos: 'b',
    showTitle: true, title: 'Coût cumulé (€) selon les mois', valAxisLabelFormatCode: '#,##0', valGridLine: { color: 'E3E9EB', size: 0.5 }, catGridLine: { style: 'none' },
    showCatAxisTitle: true, catAxisTitle: 'Mois', catAxisTitleFontSize: 10, catAxisTitleColor: HEX.muted, ...AXE });
  const T4 = (a, b, c, d, bold) => [a, b, c, d].map((t, j) => ({ text: t, options: { fontSize: 11.5, bold: bold || j === 2, color: j === 2 ? HEX.teal : HEX.night } }));
  s.addTable([
    [{ text: '', options: H }, { text: 'Rien', options: H }, { text: 'Simple', options: H }, { text: 'Complète', options: H }],
    T4('Construction', '0 €', '9 000 €', '15 750 €'),
    T4('Par mois', '1 800 €', '292 €', '318 €'),
    T4('Sur 3 ans', '64 800 €', '19 512 €', '27 203 €'),
    T4('Retour', '—', '6 mois', '11 mois', true),
  ], { x: 6.0, y: 1.25, w: 3.5, colW: [1.0, 0.8, 0.85, 0.85], border: { type: 'solid', color: 'D5E2E4', pt: 1 }, color: HEX.night, fill: { color: 'FFFFFF' }, rowH: 0.46, valign: 'middle', margin: 0.04 });
  s.addText('« Ne rien faire » coûte le plus cher : 4 jours de consolidation manuelle par mois.', { x: 6.0, y: 3.75, w: 3.5, h: 0.8, fontSize: 12.5, italic: true, color: HEX.muted, margin: 0, valign: 'top', isTextBox: true });
  s.addNotes('Hugo — 2 min. Les coûts viennent de la table finops_scenarios, calculée à partir des mesures. Les courbes se croisent au 6e mois : ensuite, la version simple économise environ 1 500 € par mois. Le ROI ne compte que le temps économisé ; la fiabilité des chiffres, la conformité et le RGPD sont un bonus non chiffré.');

  s = pres.addSlide({ masterName: 'CONTENU', sectionTitle: 'Temps 4 · Go / No-Go' });
  s.addText('Et si nos hypothèses étaient fausses ?', { placeholder: 'title' });
  badge(s, 'alexandre');
  s.addChart(pres.charts.BAR, [{ name: 'ROI à 3 ans', labels: ['1 j', '1,5 j', '2 j', '3 j', '4 j', '6 j'], values: [-37, 53, 143, 323, 503, 863] }], {
    x: 0.4, y: 1.1, w: 5.2, h: 3.4, barDir: 'col', chartColors: [HEX.teal], invertIfNegative: false, showValue: true, dataLabelPosition: 'outEnd', dataLabelFontSize: 11,
    dataLabelColor: HEX.night, dataLabelFormatCode: '0" %"', showTitle: true, title: 'ROI à 3 ans de la version simple selon le temps manuel actuel (jours par mois)',
    valAxisHidden: true, valGridLine: { style: 'none' }, catGridLine: { style: 'none' }, showLegend: false, ...AXE });
  stat(s, 5.85, 1.2, 3.65, '1,2 jour / mois', 'seuil de rentabilité sur 3 ans', C.accent1, 'Stat seuil', 26);
  card(s, 5.85, 2.7, 3.65, 1.8, 'Principaux risques', '', C.accent2, 'Risques', I.bug, true);
  puces(s, ['Pas d\'arbitre des définitions', 'Capacité Fabric oubliée allumée', 'Alerte temps réel sans destinataire'], 6.05, 3.2, 3.3, 1.25, 12);
  note(s, 'Question clé au client : combien de jours par mois l\'équipe RH consolide-t-elle ces fichiers aujourd\'hui ?', 4.62);
  s.addNotes('Alexandre — 2 min. L\'hypothèse qui pèse le plus : 4 jours de consolidation par mois. Si c\'est 1 jour, la version simple n\'est pas rentable ; dès 1,2 jour, elle l\'est sur 3 ans. Les risques et leur parade sont dans le business case.');

  s = pres.addSlide({ masterName: 'CONTENU', sectionTitle: 'Temps 4 · Go / No-Go' });
  s.addText('Notre recommandation', { placeholder: 'title' });
  badge(s, 'equipe');
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.5, y: 1.2, w: 4.35, h: 3.65, rectRadius: 0.1, fill: { color: C.accent3 }, line: { color: C.accent3 }, objectName: 'GO' });
  s.addText([{ text: 'GO', options: { fontSize: 44, bold: true, breakLine: true, fontFace: THEME.headFontFace } }, { text: 'Version simple, maintenant', options: { fontSize: 18, bold: true, breakLine: true } },
    { text: ' ', options: { fontSize: 8, breakLine: true } }, { text: 'Chaîne quotidienne + Power BI. Remboursée en 6 mois, chiffres fiables pour le COMEX dès le prochain comité.', options: { fontSize: 13.5 } }],
    { x: 0.75, y: 1.35, w: 3.85, h: 3.35, color: C.background1, margin: 0, valign: 'top', isTextBox: true });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 5.1, y: 1.2, w: 4.4, h: 3.65, rectRadius: 0.1, fill: { color: C.background2 }, line: { color: C.accent2, width: 2 }, objectName: 'NO-GO conditionnel' });
  s.addText([{ text: 'NO-GO', options: { fontSize: 36, bold: true, breakLine: true, color: HEX.coral, fontFace: THEME.headFontFace } }, { text: 'Temps réel aujourd\'hui ; GO en phase 2 si :', options: { fontSize: 14, bold: true, breakLine: true } }],
    { x: 5.35, y: 1.35, w: 3.95, h: 1.25, color: C.text1, margin: 0, valign: 'top', isTextBox: true });
  puces(s, ['un manager est désigné pour agir dans la journée', 'les badges arrivent en direct, pas en fichier', 'l\'alerte part dès 10 h de présence, avant les 12 h'], 5.35, 2.7, 3.95, 1.9, 13);
  s.addNotes('Toute l\'équipe, Antoine conclut — 2 min. GO pour la version simple : elle répond à 4 besoins sur 5 et se rembourse en 6 mois. NO-GO pour le temps réel aujourd\'hui : il coûte 2 564 € de plus par an et n\'alerte qu\'une fois la journée dépassée. Il devient un GO quand les 3 conditions sont réunies ; le prototype existe déjà.');

  // ================================================================ Conclusion
  pres.addSection({ title: 'Conclusion' });
  s = pres.addSlide({ masterName: 'CONTENU', sectionTitle: 'Conclusion' });
  s.addText('Toute la démarche est documentée', { placeholder: 'title' });
  badge(s, 'antoine');
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.5, y: 1.15, w: 5.25, h: 3.15, rectRadius: 0.06, fill: { color: 'FFFFFF' }, line: { color: 'D5E2E4', width: 1 }, objectName: 'Cadre site' });
  s.addImage({ path: MEDIAS + '/capture_mkdocs.png', x: 0.58, y: 1.22, w: 5.09, h: 2.98, altText: 'Site de documentation MkDocs : page de la chaîne batch', objectName: 'Capture MkDocs' });
  s.addText('Site MkDocs : 14 pages de flux et de schémas, diagrammes Mermaid', { x: 0.5, y: 4.4, w: 5.25, h: 0.4, fontSize: 12, italic: true, color: HEX.muted, margin: 0, isTextBox: true });
  card(s, 6.0, 1.15, 3.5, 3.65, 'Les livrables de la séance', '', C.accent4, 'Livrables', I.list, true);
  puces(s, ['Compte rendu du Data Lake', 'Temps 1 : qualification métier', 'Temps 2 : explication sans jargon', 'Temps 3 : architecture et FinOps', 'Temps 4 : business case Go / No-Go', 'Journal de 24 décisions', 'Code et notebooks sur GitHub'], 6.2, 1.7, 3.15, 3.0, 12.5);
  s.addNotes('Antoine — 1 min. Tout ce que nous avons présenté est documenté et versionné sur GitHub : un document par Temps, le compte rendu de la mise en place des données, et un site de documentation qui montre chaque flux et chaque schéma en diagramme. N\'importe qui peut reprendre le projet, et rejouer la chaîne en 2 minutes.');

  s = pres.addSlide({ masterName: 'CONTENU', sectionTitle: 'Conclusion' });
  s.addText('Avancement par jalon', { placeholder: 'title' });
  badge(s, 'antoine');
  const J = [['J1', 'Comprendre', 'Fait', C.accent3], ['J2', 'Cadrer le besoin', 'À finaliser', C.accent1], ['J3', 'KPI et qualité', 'Fait', C.accent3], ['J4', 'Concevoir, chiffrer', 'Fait', C.accent3], ['J5', 'Chaîne de données', 'Fait', C.accent3], ['J6', 'Power BI', 'Fait', C.accent3], ['J7', 'Restitution', 'En cours', C.accent1]];
  s.addShape(pres.shapes.LINE, { x: 0.8, y: 1.55, w: 8.4, h: 0, line: { color: 'C9D6D9', width: 3 } });
  J.forEach(([j, t, st, c], i) => {
    const x = 0.55 + i * 1.3;
    s.addShape(pres.shapes.OVAL, { x: x + 0.25, y: 1.3, w: 0.5, h: 0.5, fill: { color: c }, line: { color: c }, objectName: `Jalon ${j}` });
    s.addText(j, { x: x + 0.25, y: 1.3, w: 0.5, h: 0.5, fontSize: 12, bold: true, color: 'FFFFFF', align: 'center', valign: 'middle', margin: 0, isTextBox: true });
    s.addText([{ text: t, options: { bold: true, breakLine: true, fontSize: 11.5 } }, { text: st, options: { fontSize: 11, color: HEX.muted } }], { x, y: 1.9, w: 1.0, h: 0.8, color: C.text1, align: 'center', valign: 'top', margin: 0, isTextBox: true });
  });
  [['21', 'tâches au Kanban initial', I.list], ['24', 'décisions tracées (D01 à D24)', I.flag], ['11', 'risques suivis chaque semaine', I.bug], ['6', 'notebooks versionnés et rejouables', I.git]]
    .forEach(([b, t, img], i) => {
      const x = 0.5 + i * 2.27;
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 3.0, w: 2.1, h: 1.6, rectRadius: 0.1, fill: { color: C.background2 }, line: { color: C.background2 }, objectName: `Pilotage ${i + 1}` });
      s.addShape(pres.shapes.OVAL, { x: x + 0.15, y: 3.15, w: 0.45, h: 0.45, fill: { color: C.accent4 }, line: { color: C.accent4 } });
      s.addImage({ data: img, x: x + 0.26, y: 3.26, w: 0.23, h: 0.23 });
      s.addText(b, { x: x + 0.7, y: 3.1, w: 1.3, h: 0.55, fontSize: 28, bold: true, color: C.accent4, fontFace: THEME.headFontFace, margin: 0, valign: 'middle', isTextBox: true });
      s.addText(t, { x: x + 0.15, y: 3.75, w: 1.85, h: 0.75, fontSize: 12, color: C.text1, margin: 0, valign: 'top', isTextBox: true });
    });
  s.addNotes('Antoine — 1 min 30. Le planning suit les 7 jalons. Fait : J1, J3, J4 (architecture, coûts, scénarios), J5 (chaîne de données), J6 (tableau de bord vérifié, 16 KPI identiques). À finaliser : J2 (user stories). Pilotage Scrum : Kanban, journal des décisions — aucune règle ne change sans trace —, registre des risques revu chaque semaine.');

  s = pres.addSlide({ masterName: 'CONTENU', sectionTitle: 'Conclusion' });
  s.addText('Ce dont nous avons besoin pour avancer', { placeholder: 'title' });
  badge(s, 'hugo');
  [['Désigner un arbitre', 'Qui tranche entre définitions groupe et locales ?', I.gavel], ['Confirmer le temps manuel', 'Combien de jours par mois aujourd\'hui ?', I.clock], ['Répondre aux 5 relances', 'Absences, turnover, devise, régime, départs', I.mail]]
    .forEach(([t, b, img], i) => card(s, 0.5 + i * 3.05, 1.2, 2.85, 1.65, t, b, C.accent1, `Besoin ${i + 1}`, img));
  card(s, 0.5, 3.1, 9.0, 1.75, 'Prochaines étapes si le GO est donné', '', C.accent3, 'Étapes', I.road, true);
  puces(s, ['Semaine 1 : valider les hypothèses, déployer la chaîne dans Fabric avec arrêt automatique', 'Semaine 2 : publier le rapport Power BI, ouvrir les accès, appliquer les droits par couche', 'À 3 mois : bilan du temps économisé et du coût réel, décision sur la phase 2'], 0.7, 3.6, 8.6, 1.2, 12.5);
  s.addNotes('Hugo — 1 min 30. Trois demandes au client, sans lesquelles les chiffres restent des hypothèses. Puis le plan si le GO est donné, avec un point de décision à 3 mois pour le temps réel.');

  s = pres.addSlide({ masterName: 'TITRE', sectionTitle: 'Conclusion' });
  s.addText('Merci. Des questions ?', { placeholder: 'title' });
  s.addText('Hugo · Alexandre · Suzanne · Antoine', { placeholder: 'body' });
  s.addNotes('Tous. Questions probables : pourquoi pas tout en temps réel ? Que se passe-t-il si le client change une règle ? D\'où viennent les prix ? Pourquoi 35 % reste inexpliqué ? Réponses dans les documents J05 (Temps 1, 2, 4) et J04 (Temps 3).');

  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log('écrit', OUT);
})();
