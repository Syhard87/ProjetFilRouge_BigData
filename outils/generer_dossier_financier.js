// Dossier financier pour l'oral (profil financier) — Projet fil rouge GlobalTech RH
// Usage : NODE_PATH=<node_modules avec pptxgenjs, react, react-icons, sharp> PPTX_SKILL=<dossier du skill pptx> OUT=deck.pptx node outils/generer_dossier_financier.js
const path = require('path');
const fs = require('fs');
const pptxgen = require('pptxgenjs');
const React = require('react');
const ReactDOMServer = require('react-dom/server');
const sharp = require('sharp');
const fa = require('react-icons/fa6');
const { applyTheme } = require(process.env.PPTX_SKILL + '/scripts/apply_theme.js');

const OUT = process.env.OUT;

const THEME = {
  name: 'GlobalTech RH', headFontFace: 'Cambria', bodyFontFace: 'Calibri',
  colors: { dk1: '0B3C49', lt1: 'FFFFFF', dk2: '082B35', lt2: 'E8F1F2', accent1: 'F2A541', accent2: 'E76F51',
    accent3: '2A9D8F', accent4: '6C7BD9', accent5: 'C9824A', accent6: 'AEB8C2', hlink: '2A9D8F', folHlink: '6C7BD9' },
};
const HEX = { night: '0B3C49', deep: '082B35', ice: 'E8F1F2', amber: 'F2A541', coral: 'E76F51', teal: '2A9D8F', indigo: '6C7BD9', muted: '5E7A82', grey: 'B9C6CA' };

const pres = new pptxgen();
pres.layout = 'LAYOUT_16x9'; // 10 x 5.625
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = 'Projet fil rouge — GlobalTech RH — dossier financier';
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


// Chiffres : tous issus de nb_06_finops (mesures) et de la grille de prix sourcée (cellule 1), taux 0,86 €/$
const EUR = (v, d = 0) => v.toLocaleString('fr-FR', { minimumFractionDigits: d, maximumFractionDigits: d }).replace(/ /g, ' ') + ' €';
const H = { bold: true, color: 'FFFFFF', fill: { color: HEX.night }, fontSize: 11.5 };
const cel = (t, o = {}) => ({ text: t, options: { fontSize: 11, ...o } });
const tableau = (s, lignes, y, colW, rowH = 0.42, x = 0.5, w = 9.0) => s.addTable(lignes, { x, y, w, colW, border: { type: 'solid', color: 'D5E2E4', pt: 1 },
  color: HEX.night, fill: { color: 'FFFFFF' }, rowH, valign: 'middle', margin: 0.05 });

(async () => {
  const ICON = {};
  for (const [k, p] of Object.entries(TEAM)) ICON[k] = await icon(p.icon, 'FFFFFF');
  const W = (Comp) => icon(Comp, 'FFFFFF');
  const I = {
    euro: await W(fa.FaEuroSign), clock: await W(fa.FaClock), chart: await W(fa.FaChartLine), shield: await W(fa.FaShieldHalved),
    pause: await W(fa.FaPowerOff), ruler: await W(fa.FaRulerCombined), users: await W(fa.FaUsers), bell: await W(fa.FaBell),
    file: await W(fa.FaFileExcel), filter: await W(fa.FaFilter), table: await W(fa.FaTableCells), monitor: await W(fa.FaDisplay),
    gavel: await W(fa.FaGavel), badge: await W(fa.FaIdBadge), bolt: await W(fa.FaBolt), list: await W(fa.FaListCheck), flag: await W(fa.FaFlagCheckered),
  };
  let s;

  // ================================================================ 1. Titre
  pres.addSection({ title: 'Introduction' });
  s = pres.addSlide({ masterName: 'TITRE', sectionTitle: 'Introduction' });
  s.addText('Des chiffres RH fiables : combien ça coûte, combien ça rapporte', { placeholder: 'title' });
  s.addText('Dossier financier · Projet fil rouge GlobalTech Industries · Groupe 6 RH', { placeholder: 'body' });
  MEMBRES.forEach((k, i) => {
    const p = TEAM[k], x = 0.6 + i * 2.25;
    s.addShape(pres.shapes.OVAL, { x, y: 3.75, w: 0.6, h: 0.6, fill: { color: p.color }, line: { color: p.color }, objectName: `Avatar ${p.name}` });
    s.addImage({ data: ICON[k], x: x + 0.16, y: 3.91, w: 0.28, h: 0.28 });
    s.addText([{ text: p.name, options: { bold: true, breakLine: true, fontSize: 15 } }, { text: p.role, options: { fontSize: 11 } }],
      { x: x + 0.7, y: 3.7, w: 1.5, h: 0.75, color: C.background1, margin: 0, valign: 'middle', isTextBox: true });
  });
  s.addNotes('Antoine — 30 s. Ce dossier répond à trois questions de financier : combien la solution coûte (investissement et fonctionnement), combien elle rapporte, et comment on garde les coûts sous contrôle. Les durées et consommations sont mesurées sur notre chaîne ; seuls les prix unitaires et les volumes métier sont des hypothèses, toutes sourcées.');

  // ================================================================ 2. La décision en 4 chiffres
  s = pres.addSlide({ masterName: 'CONTENU', sectionTitle: 'Introduction' });
  s.addText('La décision en quatre chiffres', { placeholder: 'title' });
  badge(s, 'antoine');
  [['9 000 €', 'investissement (CAPEX) : 20 jours de construction', C.accent4], ['292 €', 'par mois de fonctionnement (OPEX), travail humain compris', C.accent3],
   ['6 mois', 'pour récupérer l\'investissement', C.accent1], ['+45 288 €', 'de gain net sur 3 ans face à « ne rien faire »', C.accent3]]
    .forEach(([b, t, c], i) => stat(s, 0.5 + i * 2.27, 1.2, 2.1, b, t, c, `Chiffre ${i + 1}`, 26));
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.5, y: 2.85, w: 4.35, h: 2.0, rectRadius: 0.1, fill: { color: C.accent3 }, line: { color: C.accent3 }, objectName: 'GO' });
  s.addText([{ text: 'GO', options: { bold: true, fontSize: 30, breakLine: true, fontFace: THEME.headFontFace } },
    { text: 'Version simple : chaîne quotidienne + tableau de bord. Remplace 3,5 jours par mois de consolidation Excel.', options: { fontSize: 13 } }],
    { x: 0.7, y: 2.95, w: 3.95, h: 1.8, color: C.background1, margin: 0, valign: 'top', isTextBox: true });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 5.1, y: 2.85, w: 4.4, h: 2.0, rectRadius: 0.1, fill: { color: C.background2 }, line: { color: C.accent2, width: 2 }, objectName: 'NO-GO' });
  s.addText([{ text: 'NO-GO (pour l\'instant)', options: { bold: true, fontSize: 22, breakLine: true, color: HEX.coral, fontFace: THEME.headFontFace } },
    { text: 'Temps réel : +2 564 € par an pour une alerte qui arrive trop tard. À rouvrir en phase 2, sous 3 conditions.', options: { fontSize: 13 } }],
    { x: 5.3, y: 2.95, w: 4.0, h: 1.8, color: C.text1, margin: 0, valign: 'top', isTextBox: true });
  s.addNotes('Antoine — 1 min 30. Le résumé pour le décideur. Investissement de 9 000 € (CAPEX, 20 jours à 450 €), fonctionnement de 292 € par mois (OPEX), dont 67 € de technique et 225 € de travail humain résiduel. Retour sur investissement en 6 mois. Le temps réel est écarté pour l\'instant : il coûte 2 564 € de plus par an et n\'apporte que quelques heures d\'avance.');

  // ================================================================ 3. Les flux et leur coût
  pres.addSection({ title: 'Flux et coûts' });
  s = pres.addSlide({ masterName: 'CONTENU', sectionTitle: 'Flux et coûts' });
  s.addText('Le chemin d\'un chiffre et son coût', { placeholder: 'title' });
  badge(s, 'antoine');
  const etape = (x, y, w, titre, sous, cout, color, img) => {
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h: 1.25, rectRadius: 0.08, fill: { color: C.background2 }, line: { color, width: 1.5 }, objectName: `Étape ${titre}` });
    s.addShape(pres.shapes.OVAL, { x: x + 0.1, y: y + 0.1, w: 0.38, h: 0.38, fill: { color }, line: { color } });
    s.addImage({ data: img, x: x + 0.19, y: y + 0.19, w: 0.2, h: 0.2 });
    s.addText(titre, { x: x + 0.53, y: y + 0.08, w: w - 0.6, h: 0.42, fontSize: 12, bold: true, color: C.text1, margin: 0, valign: 'middle', isTextBox: true });
    s.addText(sous, { x: x + 0.1, y: y + 0.52, w: w - 0.2, h: 0.4, fontSize: 9.5, color: HEX.muted, margin: 0, valign: 'top', isTextBox: true });
    s.addText(cout, { x: x + 0.1, y: y + 0.9, w: w - 0.2, h: 0.3, fontSize: 12, bold: true, color, margin: 0, valign: 'middle', isTextBox: true });
  };
  const fl = (x, y, color) => s.addShape(pres.shapes.LINE, { x, y, w: 0.18, h: 0, line: { color, width: 2, endArrowType: 'triangle' } });
  [['Fichiers RH', '15 sources existantes', '0 €', I.file], ['Contrôle', 'Bronze → Silver, rejets tracés', '6,81 €/mois*', I.filter],
   ['Préparation', 'Gold : modèle prêt à lire', '< 0,01 €/mois', I.table], ['Tableau de bord', 'Power BI, 5 lecteurs', '60,20 €/mois', I.monitor],
   ['Décision', 'COMEX, DRH', '225 €/mois**', I.gavel]]
    .forEach(([t, st, c, img], i) => { etape(0.5 + i * 1.84, 1.2, 1.66, t, st, c, C.accent3, img); if (i < 4) fl(0.5 + i * 1.84 + 1.66, 1.825, HEX.teal); });
  s.addText('Chaque jour', { x: 0.5, y: 0.98, w: 3, h: 0.22, fontSize: 10.5, bold: true, color: HEX.teal, margin: 0, isTextBox: true });
  s.addText('En option (phase 2) : en continu', { x: 0.5, y: 2.68, w: 4, h: 0.22, fontSize: 10.5, bold: true, color: HEX.coral, margin: 0, isTextBox: true });
  [['Badgeuse', 'pointage d\'entrée et de sortie', '0 €', I.badge], ['File d\'attente', 'Kafka', 'VM 24 h/24', I.list],
   ['Règle des 12 h', 'Flink', '26,13 €/mois', I.bolt], ['Alerte', 'manager, RH', '—', I.bell]]
    .forEach(([t, st, c, img], i) => { etape(0.5 + i * 1.84, 2.9, 1.66, t, st, c, C.accent2, img); if (i < 3) fl(0.5 + i * 1.84 + 1.66, 3.525, HEX.coral); });
  s.addText('* capacité Fabric F2 allumée 1 h par jour ouvré   ** ½ jour de vérification humaine par mois (450 €/jour)', { x: 0.5, y: 4.3, w: 9.0, h: 0.3, fontSize: 10, italic: true, color: HEX.muted, margin: 0, isTextBox: true });
  note(s, 'Le calcul est presque gratuit : ce qui coûte, ce sont les licences de lecture et le temps humain.', 4.62);
  s.addNotes('Antoine — 2 min. Le flux en langage métier. En haut, la chaîne quotidienne : on reçoit les fichiers RH, on les contrôle (les lignes douteuses sont mises de côté et tracées), on prépare un modèle lisible, on l\'affiche dans Power BI, la direction décide. Sous chaque étape, son coût mensuel. En bas, l\'option temps réel : chaque badge passe dans une file d\'attente, une règle détecte les journées de plus de 12 h, une alerte part. Coût : 26 € par mois pour une machine allumée en permanence.');

  // ================================================================ 4. Où va l'argent
  s = pres.addSlide({ masterName: 'CONTENU', sectionTitle: 'Flux et coûts' });
  s.addText('Où vont les 93 € par mois', { placeholder: 'title' });
  badge(s, 'antoine');
  s.addChart(pres.charts.DOUGHNUT, [{ name: 'Coût mensuel', labels: ['Licences Power BI', 'Temps réel (VM)', 'Calcul quotidien'], values: [60.2, 26.13, 6.81] }], {
    x: 0.4, y: 1.1, w: 4.6, h: 3.45, holeSize: 55, chartColors: [HEX.indigo, HEX.coral, HEX.teal], showPercent: true, showValue: false, showLegend: true, legendPos: 'b',
    dataLabelColor: 'FFFFFF', dataLabelFontSize: 11, showTitle: true, title: 'Coût technique mensuel : 93,15 €', ...AXE });
  card(s, 5.3, 1.2, 4.2, 1.05, '65 % : les licences de lecture', '5 lecteurs × 12,04 €/mois. C\'est le premier levier.', C.accent4, 'Part licences', I.users, true);
  card(s, 5.3, 2.38, 4.2, 1.05, '28 % : le temps réel', 'Une machine 24 h/24 pour une seule règle métier.', C.accent2, 'Part temps réel', I.bolt, true);
  card(s, 5.3, 3.56, 4.2, 1.05, '7 % : le calcul de toute la chaîne', '1 min 51 de calcul par jour : 0,01 € par exécution.', C.accent3, 'Part calcul', I.clock, true);
  note(s, 'Coût unitaire : 0,13 € par salarié suivi et par mois · 5,82 € par indicateur et par mois.', 4.7);
  s.addNotes('Antoine — 1 min 30. La structure de coût. Deux tiers pour les licences de lecture, un peu plus d\'un quart pour le temps réel, et seulement 7 % pour le calcul de toute la chaîne. En coût unitaire, c\'est 13 centimes par salarié suivi et par mois. Message pour le financier : optimiser la technique ne changerait presque rien ; les vrais leviers sont le nombre de lecteurs et la décision sur le temps réel.');

  // ================================================================ 5. Étude des 3 solutions
  pres.addSection({ title: 'Étude des solutions' });
  s = pres.addSlide({ masterName: 'CONTENU', sectionTitle: 'Étude des solutions' });
  s.addText('Trois solutions étudiées', { placeholder: 'title' });
  badge(s, 'hugo');
  [['1. Ne rien faire', 'Consolidation Excel à la main', ['Chiffres contradictoires (turnover 35 / 22 / 18 %)', 'Dépend d\'une personne', 'Aucun investissement'], '0 €', '1 800 €', '64 800 €', HEX.coral, C.accent2],
   ['2. Version simple', 'Chaîne quotidienne + Power BI', ['Un chiffre unique, contrôlé, chaque matin', 'Qualité des sources visible', 'Rejets tracés, RGPD respecté'], '9 000 €', '292 €', '19 512 €', HEX.teal, C.accent3],
   ['3. Solution complète', 'Version simple + temps réel', ['Tout le scénario 2', 'Alerte « 12 h » à la sortie du salarié', 'Une machine de plus à exploiter'], '15 750 €', '318 €', '27 203 €', HEX.amber, C.accent1]]
    .forEach(([t, st, pts, capex, opex, tco, hex, c], i) => {
      const x = 0.5 + i * 3.05;
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.15, w: 2.85, h: 3.75, rectRadius: 0.08, fill: { color: 'FFFFFF' }, line: { color: hex, width: 2 }, objectName: `Solution ${i + 1}` });
      s.addText(t, { x: x + 0.15, y: 1.22, w: 2.55, h: 0.4, fontSize: 15, bold: true, color: hex, fontFace: THEME.headFontFace, margin: 0, isTextBox: true });
      s.addText(st, { x: x + 0.15, y: 1.6, w: 2.55, h: 0.3, fontSize: 11, italic: true, color: HEX.muted, margin: 0, isTextBox: true });
      puces(s, pts, x + 0.15, 1.98, 2.55, 1.35, 11.5);
      [['Investissement', capex], ['Fonctionnement / mois', opex], ['Coût total 3 ans', tco]].forEach(([lib, v], j) => {
        s.addText(lib, { x: x + 0.15, y: 3.42 + j * 0.47, w: 1.45, h: 0.42, fontSize: 10.5, color: HEX.muted, margin: 0, valign: 'middle', isTextBox: true });
        s.addText(v, { x: x + 1.55, y: 3.42 + j * 0.47, w: 1.15, h: 0.42, fontSize: j === 2 ? 14 : 13, bold: true, color: j === 2 ? hex : HEX.night, align: 'right', margin: 0, valign: 'middle', isTextBox: true });
      });
    });
  s.addNotes('Hugo — 2 min. Trois solutions comparées sur le même horizon de 3 ans. Ne rien faire ne coûte rien à l\'achat mais 1 800 € par mois de travail manuel : c\'est la plus chère sur 3 ans. La version simple coûte 9 000 € à construire et 292 € par mois. La solution complète ajoute le temps réel : 6 750 € de construction et 26 € par mois en plus.');

  // ================================================================ 6. TCO
  s = pres.addSlide({ masterName: 'CONTENU', sectionTitle: 'Étude des solutions' });
  s.addText('Coût total sur 3 ans', { placeholder: 'title' });
  badge(s, 'hugo');
  const mois = ['0', '6', '12', '18', '24', '30', '36'];
  s.addChart(pres.charts.LINE, [
    { name: '1. Ne rien faire', labels: mois, values: [0, 10800, 21600, 32400, 43200, 54000, 64800] },
    { name: '2. Version simple', labels: mois, values: [9000, 10752, 12504, 14256, 16008, 17760, 19512] },
    { name: '3. Solution complète', labels: mois, values: [15750, 17659, 19568, 21477, 23386, 25294, 27203] },
  ], { x: 0.4, y: 1.1, w: 5.6, h: 3.5, chartColors: [HEX.coral, HEX.teal, HEX.amber], lineSize: 3, lineDataSymbol: 'none', showLegend: true, legendPos: 'b',
    showTitle: true, title: 'Coût cumulé (€) selon les mois', valAxisLabelFormatCode: '#,##0', valGridLine: { color: 'E3E9EB', size: 0.5 }, catGridLine: { style: 'none' }, ...AXE });
  tableau(s, [
    [cel('', H), cel('Simple', H), cel('Complète', H)],
    [cel('Retour sur invest.'), cel('6 mois', { bold: true, color: HEX.teal }), cel('10,6 mois')],
    [cel('ROI à 3 ans'), cel('503 %', { bold: true, color: HEX.teal }), cel('239 %')],
    [cel('Gain net 3 ans'), cel('45 288 €', { bold: true, color: HEX.teal }), cel('37 597 €')],
    [cel('Budget année 1'), cel('12 504 €'), cel('19 568 €')],
  ], 1.2, [1.45, 0.95, 0.95], 0.5, 6.15, 3.35);
  s.addNotes('Hugo — 2 min. Les courbes se croisent au 6e mois : à partir de là, la version simple économise environ 1 500 € par mois. Sur 3 ans, gain net de 45 288 € et ROI de 503 %. Approche prudente : le ROI ne compte que le temps de consolidation économisé ; la valeur de décisions justes (un plan de rétention lancé sur un faux 35 %) n\'est pas chiffrée.');
  // le tableau doit rester à droite du graphique

  // ================================================================ 7. Benchmark plateformes
  pres.addSection({ title: 'Benchmark' });
  s = pres.addSlide({ masterName: 'CONTENU', sectionTitle: 'Benchmark' });
  s.addText('Benchmark des plateformes de calcul', { placeholder: 'title' });
  badge(s, 'antoine');
  const ok = (t) => cel(t, { color: HEX.teal, bold: true }), ko = (t) => cel(t, { color: HEX.coral });
  tableau(s, [
    [cel('', H), cel('Google Colab', H), cel('Microsoft Fabric F2', H), cel('Databricks Free', H), cel('PC + Docker', H)],
    [cel('Prix', { bold: true }), ok('0 €'), cel('0,31 €/h · 7 €/mois*'), ok('0 €'), ok('0 €')],
    [cel('Facturation', { bold: true }), cel('Gratuit, offres payantes par utilisateur'), cel('À l\'heure, réservation −41 %'), cel('Gratuit avec quotas'), cel('Matériel existant')],
    [cel('Données RH réelles', { bold: true }), ko('Non : comptes personnels'), ok('Oui : tenant de l\'entreprise'), ko('Non : usage non commercial'), ko('Non')],
    [cel('Partage en équipe', { bold: true }), ok('Drive commun'), ok('Espace de travail'), ok('Espace de travail'), ko('Chacun sa machine')],
    [cel('Garantie de service', { bold: true }), ko('Aucune'), ok('Oui'), ko('Aucune'), ko('Aucune')],
    [cel('Notre usage', { bold: true }), cel('Atelier de construction', { bold: true }), cel('Production', { bold: true, color: HEX.teal }), cel('Écartée'), cel('Tests temps réel')],
  ], 1.15, [1.6, 1.85, 1.95, 1.8, 1.8], 0.45);
  note(s, '* F2 allumée 1 h par jour ouvré. Allumée 24 h/24 : 226 €/mois (134 € en réservation 1 an). Le même code tourne partout : changer de plateforme ne coûte aucune réécriture.', 4.45);
  s.addNotes('Antoine — 2 min. Quatre plateformes comparées. Colab est gratuit et partagé : c\'est notre atelier, mais il n\'est pas fait pour des données RH réelles. Fabric est payant à l\'heure, mais il garde les données dans l\'entreprise et il est intégré à Power BI : c\'est la cible. Point financier clé : la capacité Fabric se facture à l\'heure, donc on l\'éteint quand elle ne sert pas. Et comme le même code tourne partout, le choix de plateforme est réversible.');

  // ================================================================ 8. Benchmark temps réel
  s = pres.addSlide({ masterName: 'CONTENU', sectionTitle: 'Benchmark' });
  s.addText('Benchmark du temps réel', { placeholder: 'title' });
  badge(s, 'antoine');
  tableau(s, [
    [cel('Option', H), cel('Coût mensuel', H), cel('Mode de facturation', H), cel('Pour', H), cel('Contre', H)],
    [cel('Rien : alerte le lendemain matin', { bold: true }), ok('0 €'), cel('Inclus dans le batch'), cel('Gratuit, déjà en place'), cel('Quelques heures de retard')],
    [cel('Kafka + Flink sur une VM (notre prototype)', { bold: true }), cel('26,13 € (mesuré)', { bold: true }), cel('VM à l\'heure, 24 h/24'), cel('Prix maîtrisé, au programme du cours'), cel('Une machine à maintenir')],
    [cel('Fabric Eventstream', { bold: true }), cel('≥ 226 €'), cel('Capacité F2 allumée 24 h/24'), cel('Intégré à Fabric, sans serveur'), cel('8 fois plus cher')],
    [cel('Kafka managé (Azure Event Hubs)', { bold: true }), cel('À chiffrer'), cel('À l\'heure + au volume d\'événements'), cel('Sans serveur à gérer'), cel('Prix variable, devis à demander')],
  ], 1.15, [2.35, 1.4, 1.85, 1.75, 1.65], 0.55);
  note(s, 'Notre recommandation actuelle : la première ligne. Le temps réel ne sera rentable qu\'avec un manager désigné pour agir dans la journée.', 4.45);
  s.addNotes('Antoine — 2 min. Pour le temps réel, quatre options. Ne rien ajouter : l\'alerte arrive le lendemain avec le batch, pour 0 €. Notre prototype Kafka + Flink sur une petite machine : 26 € par mois, consommation mesurée. Le service équivalent intégré à Fabric impose une capacité allumée en permanence : au moins 226 € par mois. Kafka managé chez Azure se facture à l\'heure et au volume : il faudrait un devis. Aujourd\'hui, la première ligne suffit.');

  // ================================================================ 9. Licences Power BI
  s = pres.addSlide({ masterName: 'CONTENU', sectionTitle: 'Benchmark' });
  s.addText('Licences Power BI : le vrai coût', { placeholder: 'title' });
  badge(s, 'suzanne');
  const n = ['5', '50', '100', '200', '300', '354', '400', '500'];
  s.addChart(pres.charts.LINE, [
    { name: 'Power BI Pro (12,04 € par lecteur)', labels: n, values: [5, 50, 100, 200, 300, 354, 400, 500].map(v => Math.round(v * 12.04)) },
    { name: 'Capacité Fabric F64 réservée (lecteurs gratuits)', labels: n, values: n.map(() => 4267) },
  ], { x: 0.4, y: 1.1, w: 5.7, h: 3.5, chartColors: [HEX.indigo, HEX.amber], lineSize: 3, lineDataSymbol: 'circle', lineDataSymbolSize: 6, showLegend: true, legendPos: 'b',
    showTitle: true, title: 'Coût mensuel (€) selon le nombre de lecteurs', valAxisLabelFormatCode: '#,##0', valGridLine: { color: 'E3E9EB', size: 0.5 }, catGridLine: { style: 'none' },
    showCatAxisTitle: true, catAxisTitle: 'Nombre de lecteurs', catAxisTitleFontSize: 10, catAxisTitleColor: HEX.muted, ...AXE });
  stat(s, 6.35, 1.2, 3.15, '≈ 354 lecteurs', 'seuil où la capacité F64 devient moins chère que des licences Pro', C.accent1, 'Seuil licences', 24);
  card(s, 6.35, 2.7, 3.15, 1.9, 'Ce qu\'il faut retenir', '', C.accent4, 'Licences', I.users, true);
  puces(s, ['Aujourd\'hui : 5 lecteurs, 60 €/mois', 'Le prix Pro a pris +40 % en 2025 (10 → 14 $)', 'Chaque lecteur à justifier : qui décide avec ce rapport ?'], 6.55, 3.2, 2.85, 1.35, 11.5);
  s.addNotes('Suzanne — 2 min. Le poste qui pèse le plus. Chaque lecteur coûte 12 € par mois en licence Pro. Au-delà d\'environ 350 lecteurs, une capacité Fabric F64 réservée, autour de 4 270 € par mois, devient moins chère, parce que les lecteurs y sont gratuits. Calcul : prix unitaire officiel de 0,18 $ par unité de capacité et par heure, réservation à −41 %, taux de 0,86 €. Pour GlobalTech, la question à trancher n\'est pas technique : combien de personnes doivent vraiment lire ce rapport ?');

  // ================================================================ 10. FinOps
  pres.addSection({ title: 'FinOps et décision' });
  s = pres.addSlide({ masterName: 'CONTENU', sectionTitle: 'FinOps et décision' });
  s.addText('FinOps : mesurer, optimiser, piloter', { placeholder: 'title' });
  badge(s, 'antoine');
  [['Mesurer', 'Chaque exécution enregistre sa durée et sa consommation. Les coûts sont calculés, pas estimés.', I.ruler, C.accent4],
   ['Optimiser', 'Capacité éteinte hors usage : −97 %. Machine dimensionnée sur la mesure : −50 %.', I.pause, C.accent3],
   ['Piloter', 'Budget et alertes de dépassement dans Azure Cost Management. Revue du coût réel chaque mois.', I.chart, C.accent1]]
    .forEach(([t, b, img, c], i) => card(s, 0.5 + i * 3.05, 1.2, 2.85, 1.75, t, b, c, `FinOps ${i + 1}`, img));
  tableau(s, [
    [cel('Indicateur à suivre chaque mois', H), cel('Valeur de départ', H), cel('Alerte si', H)],
    [cel('Coût technique mensuel'), cel('67 € (simple) · 93 € (complète)'), cel('> 100 €')],
    [cel('Coût par salarié suivi'), cel('0,13 € / mois'), cel('> 0,20 €')],
    [cel('Heures de capacité Fabric'), cel('22 h / mois'), cel('> 30 h : la capacité n\'est pas éteinte')],
  ], 3.15, [3.4, 2.9, 2.7], 0.4);
  s.addNotes('Antoine — 2 min. La démarche FinOps en trois temps. Mesurer : chaque notebook enregistre sa propre consommation. Optimiser : éteindre la capacité hors usage divise la facture par 30, et dimensionner la machine sur la mesure la divise par 2. Piloter : un budget et des alertes de dépassement, et trois indicateurs suivis chaque mois, avec un seuil d\'alerte chacun.');

  // ================================================================ 11. Sensibilité
  s = pres.addSlide({ masterName: 'CONTENU', sectionTitle: 'FinOps et décision' });
  s.addText('Et si nos hypothèses étaient fausses ?', { placeholder: 'title' });
  badge(s, 'alexandre');
  s.addChart(pres.charts.BAR, [{ name: 'ROI à 3 ans', labels: ['1 j', '1,5 j', '2 j', '3 j', '4 j', '6 j'], values: [-37, 53, 143, 323, 503, 863] }], {
    x: 0.4, y: 1.1, w: 5.2, h: 3.4, barDir: 'col', chartColors: [HEX.teal], showValue: true, dataLabelPosition: 'outEnd', dataLabelFontSize: 11, dataLabelColor: HEX.night,
    dataLabelFormatCode: '0" %"', showTitle: true, title: 'ROI à 3 ans de la version simple selon le temps manuel actuel (jours / mois)',
    valAxisHidden: true, valGridLine: { style: 'none' }, catGridLine: { style: 'none' }, showLegend: false, ...AXE });
  stat(s, 5.85, 1.2, 3.65, '1,2 jour / mois', 'seuil de rentabilité à 3 ans', C.accent1, 'Seuil', 26);
  tableau(s, [
    [cel('Hypothèse', H), cel('Valeur', H)],
    [cel('Consolidation manuelle'), cel('4 j / mois')],
    [cel('Coût d\'une journée'), cel('450 €')],
    [cel('Lecteurs Power BI'), cel('5')],
    [cel('Taux de change'), cel('0,86 € / $')],
  ], 2.7, [2.0, 1.65], 0.36, 5.85, 3.65);
  s.addNotes('Alexandre — 2 min. L\'hypothèse qui pèse le plus : le temps passé aujourd\'hui à consolider les fichiers, fixé à 4 jours par mois. Si c\'est seulement 1 jour, la version simple n\'est pas rentable ; dès 1,2 jour par mois, elle l\'est sur 3 ans. C\'est la question à poser au client avant de signer. Les autres hypothèses ont un effet proportionnel et limité.');

  // ================================================================ 12. Recommandation
  s = pres.addSlide({ masterName: 'CONTENU', sectionTitle: 'FinOps et décision' });
  s.addText('Recommandation et plan de dépense', { placeholder: 'title' });
  badge(s, 'equipe');
  tableau(s, [
    [cel('Étape', H), cel('Quand', H), cel('Dépense', H), cel('Décision attendue', H)],
    [cel('Valider les hypothèses (temps manuel, lecteurs)'), cel('Semaine 1'), cel('0 €'), cel('Confirmer le GO')],
    [cel('Construire la version simple dans Fabric'), cel('Mois 1'), cel('9 000 € (20 j)'), cel('—')],
    [cel('Exploiter : calcul, licences, ½ jour de vérification'), cel('À partir du mois 2'), cel('292 € / mois'), cel('—')],
    [cel('Bilan : temps réellement économisé, coût réel'), cel('Mois 3'), cel('0 €'), cel('Poursuivre, ajuster les lecteurs')],
    [cel('Phase 2 : temps réel, si les 3 conditions sont réunies'), cel('Après le bilan'), cel('+6 750 € + 26 €/mois'), cel('GO ou NO-GO phase 2')],
  ], 1.15, [3.6, 1.5, 1.8, 2.1], 0.5);
  note(s, 'Budget année 1 de la version simple : 12 504 €. Les 3 conditions de la phase 2 : un manager désigné pour agir dans la journée, des badges reçus en direct, une alerte dès 10 h de présence.', 4.4);
  s.addNotes('Tous, Antoine conclut — 2 min. GO pour la version simple : 9 000 € d\'investissement, 292 € par mois, un budget de 12 504 € la première année, et un point de contrôle à 3 mois pour vérifier le gain réel. Le temps réel reste une option chiffrée, à rouvrir seulement si un manager peut agir dans la journée.');

  // ================================================================ 13. Sources
  s = pres.addSlide({ masterName: 'CONTENU', sectionTitle: 'FinOps et décision' });
  s.addText('Annexe : prix utilisés et sources', { placeholder: 'title' });
  tableau(s, [
    [cel('Élément', H), cel('Prix', H), cel('Source (relevé déc. 2026)', H)],
    [cel('Capacité Fabric F2 (2 unités)'), cel('0,36 $ / h · réservation 1 an −41 %'), cel('azure.microsoft.com/pricing/details/microsoft-fabric')],
    [cel('Capacité Fabric F64 (64 unités)'), cel('11,52 $ / h, soit 0,18 $ par unité · réservée ≈ 4 267 € / mois'), cel('Même source, calculé à partir du prix unitaire')],
    [cel('Power BI Pro'), cel('14 $ / utilisateur / mois (depuis le 01/04/2025)'), cel('microsoft.com/power-platform/products/power-bi/pricing')],
    [cel('VM Linux B2s / B2ms (Kafka + Flink)'), cel('0,0416 $ / h · 0,0832 $ / h'), cel('azure.microsoft.com/pricing/details/virtual-machines/linux (à vérifier en France)')],
    [cel('Stockage OneLake'), cel('0,023 $ / Go / mois'), cel('azure.microsoft.com/pricing/details/microsoft-fabric')],
    [cel('Durées et consommations'), cel('Mesurées (sparkMeasure, docker stats)'), cel('Notebook nb_06_finops, exécution du 02/12/2026')],
  ], 1.15, [2.6, 3.1, 3.3], 0.46);
  note(s, 'Taux de change retenu : 0,86 € pour 1 $ (hypothèse). Prix hors taxes, région États-Unis : à confirmer pour la région France Central avec le calculateur Azure.', 4.55);
  s.addNotes('Annexe à montrer si le financier demande d\'où viennent les prix. Toutes les grilles sont publiques et datées. Ce qui est mesuré : les durées de calcul et la mémoire du temps réel. Ce qui est supposé : le taux de change, le nombre de lecteurs, le coût d\'une journée et le temps manuel actuel.');

  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log('écrit', OUT);
})();
