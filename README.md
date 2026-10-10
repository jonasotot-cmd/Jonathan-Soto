# ❄️ Sista Glöden

Ett överlevnads- och strategispel för iPhone, inspirerat av genren som Whiteout Survival tillhör. Världen har frusit och dina överlevare samlas kring den sista ugnen. Håll elden vid liv, bygg ut staden, träna trupper, rekrytera hjältar och överlev snöstormarna.

Spelet är byggt som en **PWA** (webbapp som kan installeras). Den kan spelas på iPhone direkt och senare paketeras för App Store.

## Spela

**Lokalt på datorn**

```bash
npm start          # startar en server på http://localhost:8080
npm test           # kör testerna för spellogiken
```

**På iPhone**
1. Lägg upp mappen på en HTTPS-adress, till exempel GitHub Pages (Settings → Pages → välj gren).
2. Öppna adressen i Safari → Dela → **Lägg till på hemskärmen**.
3. Spelet startar då i helskärm med egen ikon och fungerar offline.

Spelet sparas automatiskt i telefonen och räknar ut vad som hänt medan du var borta (max 8 timmar).

## Spelets innehåll

| Del | Vad den gör |
|---|---|
| 🔥 Ugnen | Ger värme och drar kol. Dess nivå styr hur högt alla andra byggnader kan uppgraderas. **Överdrift** ger extra värme men drar tre gånger så mycket kol. |
| 🌡️ Temperatur | Under 0 °C blir överlevare sjuka och slutar arbeta. Sjukstugan botar dem. |
| 🌨️ Snöstormar | Kommer ungefär var 15:e minut med två minuters förvarning. Om ingen fryser under stormen får du glödsten. Stormar pausas när du inte spelar. |
| 👥 Överlevare | De arbetar i jägarstuga, sågverk och gruvor. Om det finns för få arbetare sjunker produktionen. Skydd ger plats för fler, och svält får överlevare att lämna staden. |
| ⚔️ Trupper | Infanteri, lansiärer och skyttar kontrar varandra i en cirkel. Kasernens nivå gör trupperna starkare. |
| 🗺️ Expeditioner | Oändliga nivåer med en boss var femte. Med patrullering kan du spela om förra nivån för att samla fältböcker. |
| ⭐ Hjältar | Tio hjältar i fyra sällsyntheter. De ger bonus åt trupptyper och ibland åt produktionen. Dubbletter ger stjärnor. |
| 📜 Uppdrag | En kedja av huvuduppdrag som även fungerar som introduktion och aldrig tar slut, plus dagliga uppgifter, en inloggningskalender och en gratis förrådslåda var fjärde timme. |

All balans (kostnader, tider och belöningar) finns i `js/data.js`. Spellogiken finns i `js/game.js` och har inget beroende av webbläsaren, så den kan testas med Node. Gränssnittet finns i `js/ui.js`.

## Designprinciper: engagerande utan att kräva betalning

Spelet ska vara roligt att återvända till utan att någon behöver betala:

- **Korta mål hela tiden.** Det finns alltid ett uppdrag, ett bygge eller en låda som snart blir klar. Röda prickar visar var det finns något att göra.
- **Belöning för att komma tillbaka.** Produktion sker medan du är borta, och dessutom finns dagliga uppgifter, en inloggningskalender och en låda var fjärde timme.
- **Spänning.** Snöstormar kräver planering, och vid nya hjältar finns en avslöjandeanimation.
- **Glödsten (💎) tjänas bara in i spelet** och kan inte köpas.
- **Gratis snabbning** när det är under en minut kvar, och en gratis rekrytering per dag.
- **Öppna sannolikheter och en garanti.** Sannolikheterna visas, och en legendarisk hjälte är garanterad inom 30 dragningar. Apple kräver att sannolikheter visas om dragningar någon gång blir köpbara.
- **Inga straff.** Kalendern nollställs aldrig och stormar sker inte när du är borta.

### Förslag på schysst intäktsmodell (om och när det behövs)
- Kosmetika: utseende på staden, ugnseffekter och hjältedräkter.
- Frivillig belöningsreklam, till exempel att titta på en annons för att få en extra låda. Max ett par gånger per dag.
- Ett engångsköp i stil med ”Supporterpaket” med en andra byggare permanent och bekvämlighet, men ingen styrka som går att köpa.
- Undvik att sälja glödsten i stora mängder, eftersom det skapar betala-för-att-vinna.

## Väg till App Store

1. **Mac + Xcode** behövs för att bygga iOS-appar, plus ett **Apple Developer-konto** (99 USD/år).
2. Paketera webbappen med [Capacitor](https://capacitorjs.com):
   ```bash
   npm i @capacitor/core @capacitor/cli @capacitor/ios
   npx cap init "Sista Glöden" se.dittnamn.sistagloden --web-dir .
   npx cap add ios && npx cap open ios
   ```
   Lägg helst webbfilerna i en egen mapp (till exempel `www/`) innan du gör detta.
3. Lägg till native-funktioner som påminnelser (”Bygget är klart!”, ”Stormen närmar sig”) med `@capacitor/local-notifications` och haptik med `@capacitor/haptics`.
4. Testa via TestFlight och skicka sedan in till granskning.

## Nästa steg (idéer)
- Riktig grafik och ljud i stället för emojis.
- Lokala push-notiser när byggen är klara.
- Forskningsträd, utrustning till hjältar och fler trupptiers.
- Allianser och topplistor (kräver en server, till exempel Firebase eller Supabase).
- Händelser som en bossjakt varje vecka.

> Namn, hjältar och grafik är egna. Kopiera inte material från Whiteout Survival eller andra spel. Spelidéer och genre får man inspireras av, men inte deras bilder, namn eller texter.
