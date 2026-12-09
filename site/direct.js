// Conversation en direct avec une œuvre, par le relais (outils/direct/relais.py, sur la machine de la carte
// graphique ; en local par tunnel SSH, en ligne par Caddy en wss://). Partagée par le buste (vue 3D) et les tableaux (vue 2D).
// Le micro du visiteur part vers Unmute par le relais ; le relais renvoie la voix de l'œuvre (son brut, 24 kHz)
// et des événements (prêt, interruption, erreur…). Le visage n'est pas géré ici : la vue appelle mesurer() à
// chaque image pour savoir si l'œuvre parle (volume de sa voix), et anime son visage en conséquence.
//
// creerConversation({ relais, oeuvre, langue, etat, textes, avant, apres }) :
//   relais : adresse WebSocket du relais ; oeuvre, langue : fonctions qui donnent le nom de l'œuvre et la langue ;
//   etat(cle, detail) : affiche l'état (clé de texte de l'interface ; null : rien à afficher) ; textes : clés des messages de secours
//   { micro, indisponible, occupe, sansCle } ; sansCle() : vrai si la conversation est réservée (pas de clé) ; avant() : appelé au début ; apres(effacer) : appelé à la fin.
// L'objet rendu garde l'état (actif, pret, secours, sources, journal : lus par les tests).
// Adresse du relais : ?relais= si donnée ; sinon le tunnel (ws://localhost:8765) quand la page est servie en local ;
// servie par la machine elle-même (Tailscale Funnel, *.ts.net), le relais de la même adresse ; sinon (Space) le relais
// en ligne. La clé d'accès vient de l'adresse de la page (?cle=…) : elle n'est jamais dans le code.
window.RELAIS_EN_LIGNE = "wss://ex-voco.tailabaf03.ts.net/relais";
// Sans clé, sur le site en ligne, la conversation est réservée aux invités : on n'ouvre ni le micro ni le relais,
// les réponses enregistrées s'affichent tout de suite (choix de Zoé, 2026-12-08).
window.sansCle = (reglages) =>
  !["localhost", "127.0.0.1", ""].includes(location.hostname) && !reglages.get("cle") && !reglages.get("relais");
window.adresseRelais = (reglages) => {
  const locale = ["localhost", "127.0.0.1", ""].includes(location.hostname);
  const enLigne = location.hostname.endsWith(".ts.net") ? `wss://${location.host}/relais` : window.RELAIS_EN_LIGNE;
  const adresse = new URL(reglages.get("relais") ?? (locale ? "ws://localhost:8765" : enLigne));
  if (reglages.get("cle")) adresse.searchParams.set("cle", reglages.get("cle"));
  return adresse.href;
};

// Mention « visage animé par AURA » (2026-12-08) : pendant les réponses enregistrées et les bonjours, où AURA a calculé
// le visage à partir de cette voix ; jamais pendant la conversation en direct (boucles, lèvres non synchronisées).
window.mentionAura = (montrer) => {
  const e = document.getElementById("mention-aura");
  if (!e) return;
  // visibility plutôt que hidden : la ligne garde sa place, le tableau ne saute pas quand la mention apparaît.
  e.textContent = window.ui.t("mention-aura");
  e.style.visibility = montrer ? "visible" : "hidden";
};

window.creerConversation = (options) => {
  // Capte le micro, rééchantillonne à 24 kHz et envoie des paquets de 1920 échantillons (80 ms) en int16.
  const PROCESSEUR_MICRO = `
    class Micro extends AudioWorkletProcessor {
      constructor() { super(); this.pas = sampleRate / 24000; this.t = 0; this.der = 0;
                      this.paquet = new Int16Array(1920); this.n = 0; }
      pousser(v) { this.paquet[this.n++] = Math.max(-1, Math.min(1, v)) * 32767;
                   if (this.n === 1920) { this.port.postMessage(this.paquet.buffer, [this.paquet.buffer]);
                                          this.paquet = new Int16Array(1920); this.n = 0; } }
      process(entrees) {
        const x = entrees[0][0];
        if (!x) return true;
        for (; this.t < x.length - 1; this.t += this.pas) {
          if (this.t < 0) { this.pousser(this.der + (x[0] - this.der) * (this.t + 1)); continue; }
          const i = Math.floor(this.t), f = this.t - i;
          this.pousser(x[i] + (x[i + 1] - x[i]) * f);
        }
        this.t -= x.length; this.der = x[x.length - 1];
        return true;
      }
    }
    registerProcessor("micro", Micro);`;

  const c = { actif: false, pret: false, parle: false, secours: false, ws: null, ctx: null, flux: null,
              sources: new Set(), prochain: 0, analyseur: null, mesure: null, dernierSon: 0, journal: [] };
  const etat = options.etat;

  function couperVoix() { // interruption : on vide tout ce qui restait à jouer
    for (const s of c.sources) s.stop();
    c.sources.clear();
    c.prochain = 0;
  }
  // Astuce « vous pouvez l'interrompre » (Zoé, 2026-12-08) : montrée quand l'œuvre commence à parler, une fois par
  // conversation ; cachée à la première interruption, à la fin de la première réponse, ou à l'arrêt.
  function astuce(montrer) {
    const e = document.getElementById("interrompre");
    if (!e) return;
    e.hidden = !montrer;
    if (montrer) e.textContent = window.ui.t("interrompre");
  }
  function jouer(octets) {
    if (!c.astuceVue) { c.astuceVue = true; astuce(true); }
    const pcm = new Int16Array(octets), ctx = c.ctx;
    const tampon = ctx.createBuffer(1, pcm.length, 24000);
    const canal = tampon.getChannelData(0);
    for (let i = 0; i < pcm.length; i++) canal[i] = pcm[i] / 32768;
    const source = ctx.createBufferSource();
    source.buffer = tampon;
    source.connect(c.analyseur);
    c.prochain = Math.max(c.prochain, ctx.currentTime + 0.05);
    source.start(c.prochain);
    c.prochain += tampon.duration;
    c.sources.add(source);
    source.onended = () => c.sources.delete(source);
  }

  c.commencer = async () => {
    if (options.sansCle?.()) { // conversation réservée : réponses enregistrées, sans demander le micro
      c.secours = true;
      etat(options.textes.sansCle);
      return c.terminer(false);
    }
    c.actif = true;
    options.avant();
    etat("connexion");
    try {
      c.flux = await navigator.mediaDevices.getUserMedia({
        audio: { echoCancellation: true, noiseSuppression: true, channelCount: 1 } });
    } catch (e) { etat("erreur", window.ui.t(options.textes.micro)); c.secours = true; return c.terminer(false); }
    const ctx = (c.ctx = new AudioContext());
    await ctx.resume(); // le micro est autorisé : le son peut démarrer
    await ctx.audioWorklet.addModule(URL.createObjectURL(new Blob([PROCESSEUR_MICRO], { type: "text/javascript" })));
    const micro = new AudioWorkletNode(ctx, "micro");
    ctx.createMediaStreamSource(c.flux).connect(micro);
    c.analyseur = ctx.createAnalyser();
    c.analyseur.fftSize = 1024;
    c.analyseur.connect(ctx.destination);
    c.mesure = new Float32Array(c.analyseur.fftSize);
    const ws = (c.ws = new WebSocket(options.relais));
    ws.binaryType = "arraybuffer";
    // Le relais choisit la consigne et la voix de l'œuvre d'après son nom (liste fixée côté serveur).
    ws.onopen = () => ws.send(JSON.stringify({ type: "debut", langue: options.langue(), oeuvre: options.oeuvre() }));
    ws.onerror = () => { etat("erreur", ""); };
    ws.onclose = () => {
      if (!c.actif) return;
      if (!c.pret) { // la conversation n'a jamais commencé : message de secours
        c.secours = true;
        etat(c.motif === "occupe" ? options.textes.occupe : options.textes.indisponible);
      }
      c.terminer(false);
    };
    ws.onmessage = (m) => {
      if (m.data instanceof ArrayBuffer) return jouer(m.data);
      const d = JSON.parse(m.data);
      if (d.type !== "texte" && d.type !== "ecoute") c.journal.push([performance.now(), d.type]);
      if (d.type === "pret") {
        c.pret = true;
        etat(null); // prêt : plus de « Connexion… » ; « écoute » / « parle » ne sont plus affichés (choix de Zoé, 2026-12-07)
        micro.port.onmessage = (e) => { if (ws.readyState === WebSocket.OPEN) ws.send(e.data); };
      } else if (d.type === "interrompue") {
        couperVoix();
        astuce(false);
      } else if (d.type === "fin_reponse") {
        astuce(false);
      } else if (d.type === "erreur" && d.code) {
        c.motif = d.code; // refus du relais (clé, occupé) : le message vient à la fermeture
      } else if (d.type === "erreur") {
        etat("erreur", window.ui.t("incident")); // jamais le texte brut d'Unmute (gardé dans le journal du relais)
      } else if (d.type === "ecoute") {
        // Ce que l'œuvre a compris du visiteur, affiché en petit (tests, 2026-12-07). Après 1,5 s sans mot,
        // une nouvelle phrase remplace l'ancienne.
        const maintenant = performance.now();
        if (maintenant - (c.dernierMot ?? 0) > 1500) c.compris = "";
        c.dernierMot = maintenant;
        c.compris = (c.compris + " " + d.delta).trim();
        const e = document.getElementById("entendu");
        if (e) { e.hidden = false; e.textContent = `« ${c.compris} »`; }
      }
      // « texte » (ce que dit l'œuvre) n'est pas affiché : choix de Zoé, l'état suffit.
    };
  };

  c.terminer = (effacer = true) => {
    c.actif = false;
    c.ws?.close();
    c.flux?.getTracks().forEach((p) => p.stop());
    couperVoix();
    c.ctx?.close();
    Object.assign(c, { ws: null, ctx: null, flux: null, analyseur: null, pret: false, parle: false, motif: null,
                       astuceVue: false });
    astuce(false);
    const e = document.getElementById("entendu");
    if (e) { e.hidden = true; e.textContent = ""; }
    c.compris = ""; c.dernierMot = 0;
    options.apres(effacer);
  };

  // À appeler à chaque image pendant la conversation : l'œuvre parle-t-elle (volume de sa voix) ?
  // Tolère les petites pauses entre les mots (300 ms). Met aussi à jour l'état « écoute » / « parle ».
  c.mesurer = () => {
    if (!c.actif || !c.analyseur) return false;
    c.analyseur.getFloatTimeDomainData(c.mesure);
    let somme = 0;
    for (const v of c.mesure) somme += v * v;
    const volume = Math.sqrt(somme / c.mesure.length);
    const maintenant = performance.now();
    if (volume > 0.015) c.dernierSon = maintenant;
    const parle = maintenant - c.dernierSon < 300;
    if (c.pret) c.parle = parle;
    return parle;
  };
  return c;
};
