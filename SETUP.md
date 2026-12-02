# Setup: de werkomgeving opzetten

Zo zet je vóór de trainingsdag je werkomgeving op: de programma's installeren, de oefenrepo ophalen, ze openen in een dev container en controleren dat alles werkt. Reken op ongeveer een uur, waarvan het grootste deel wachten. Volg de stappen in volgorde. Elk commando kopieer je met de kopieerknop rechtsboven het commando.

## In het kort

> **Voor iedereen, van starter tot ervaren gebruiker**
>
> Deze handleiding is bewust volledig, zodat iedereen met dezelfde werkende omgeving aan de dag begint, wat de voorkennis ook is. Daarom staat hier en daar uitleg die voor jou vanzelfsprekend kan zijn. Staat een programma al op je laptop of ken je een stap al, sla hem dan gerust over. Zorg alleen dat de controles van stap 4 bij jou slagen.

> **Hoe je omgeving in elkaar zit**
>
> Je werkt in een **dev container**: een Docker-container met Python, Java, Spark en de projecttools, beschreven in de map `.devcontainer` van de oefenrepo. VS Code draait op je laptop, maar de terminal, de extensies en Copilot werken in de container. Je hoeft dus zelf geen Python, Java of Spark te installeren, en iedereen krijgt dezelfde cijfers. De container bouwen duurt de eerste keer 10 tot 20 minuten; doe het daarom vóór de dag.

Je gebruikt twee soorten vensters. Elke stap zegt in welk venster je werkt:

| Venster | Hoe je het opent | Je herkent het aan |
| --- | --- | --- |
| **PowerShell** op je laptop | Startmenu → typ `PowerShell` → *Windows PowerShell*. Vraagt een stap *PowerShell als administrator*, klik dan met de rechtermuisknop → *Als administrator uitvoeren*. | De prompt `PS C:\Users\...>` |
| **Terminal in de container** | In VS Code, nadat de container gestart is (stap 3): menu **Terminal → New Terminal**. | Linksonder in VS Code staat *Dev Container: boma-mfg*, en de prompt bevat `/workspaces/boma-mfg` |

Fabric online is niet nodig voor de oefeningen. Je organisatie regelt vooraf je Copilot-licentie en de toegang tot de oefenrepo; twijfel je, vraag het dan aan je trainer.

## Wat je nodig hebt

| Onderdeel | Waarvoor |
| --- | --- |
| **VS Code** met de extensies GitHub Copilot Chat en Dev Containers | Het venster waarin je werkt en met Copilot praat. |
| **Docker** (Docker Desktop, Rancher Desktop of Podman Desktop), met WSL 2 op Windows | Draait de container waarin je oefent. |
| **Git** | De oefenrepo ophalen en wisselen tussen de startpunten van de oefeningen. |
| **GitHub-account met Copilot-licentie**, aangemeld in VS Code | Zonder licentie geen Copilot Chat, Plan mode of Agent mode. |
| **Power BI Desktop** (aanbevolen, alleen Windows) | Optioneel: het semantisch model van oefening 9 openen en bekijken. De oefening lukt ook zonder. |

## Stap 1 · Programma's installeren (eenmalig, ongeveer 30 minuten)

Werk je op een laptop van je werkgever en mag je zelf niets installeren, vraag dan je IT-dienst om deze stap uit te voeren. Werk je op een Mac, kijk dan naar het kader onderaan deze stap.

**1a. WSL 2 aanzetten.** Docker heeft op Windows het Windows Subsystem for Linux nodig. Open **PowerShell als administrator** en voer uit:

**PowerShell als administrator**

```powershell
wsl --install --no-distribution
```

Herstart je laptop als Windows daarom vraagt. Staat WSL al aan, dan zegt het commando dat en hoef je niets te doen.

**1b. VS Code, Git en Docker Desktop installeren.** Open een gewone **PowerShell** en voer uit. Klik *Ja* als Windows om toestemming vraagt:

**PowerShell**

```powershell
winget install --id Microsoft.VisualStudioCode -e --accept-source-agreements --accept-package-agreements
winget install --id Git.Git -e --accept-source-agreements --accept-package-agreements
winget install --id Docker.DockerDesktop -e --accept-source-agreements --accept-package-agreements
```

Staat een programma er al, dan meldt `winget` dat en gaat het verder. Werkt `winget` niet, download de installers dan van code.visualstudio.com, git-scm.com en docker.com, en installeer ze met de standaardinstellingen.

**1c. Docker Desktop starten.** Startmenu → *Docker Desktop*. Aanvaard de voorwaarden. Aanmelden bij Docker is niet nodig: klik *Skip*. Wacht tot linksonder in Docker Desktop *Engine running* staat.

**1d. Controleren.** Sluit PowerShell en open een **nieuwe PowerShell**, zodat de nieuwe programma's gevonden worden. Voer uit:

**PowerShell**

```powershell
git --version
docker --version
code --version
docker run --rm hello-world
```

Je ziet de versies van Git, Docker en VS Code, en daarna de zin `Hello from Docker!`. Geeft `docker run` een fout, kijk dan of Docker Desktop draait (1c).

**1e. VS Code-extensies installeren.** In dezelfde PowerShell:

**PowerShell**

```powershell
code --install-extension ms-vscode-remote.remote-containers
code --install-extension GitHub.copilot-chat
```

**1f. Je naam instellen voor Git.** Git zet die bij elke commit die je tijdens de oefeningen maakt; de container neemt ze over van je laptop. Vervang naam en e-mailadres door de jouwe, en voer uit in **PowerShell**:

**PowerShell**

```powershell
git config --global user.name "Voornaam Achternaam"
git config --global user.email "voornaam.achternaam@bedrijf.be"
```

**1g. Aanmelden bij GitHub Copilot.** Open VS Code (Startmenu → *Visual Studio Code*). Klik linksonder op het **profielicoon** → *Sign in with GitHub to use GitHub Copilot*. Je browser opent: meld je aan met het GitHub-account dat de Copilot-licentie heeft en klik *Authorize*. Terug in VS Code staat rechtsonder het Copilot-icoon zonder streep erdoor.

> **Op een Mac**
>
> Gebruik de app **Terminal** waar hier *PowerShell* staat, en `~/training` waar `C:\training` staat. WSL (1a) is niet nodig. Installeer de programma's met Homebrew (commando hieronder) en start daarna Docker Desktop zoals in 1c. Zodat het commando `code` werkt: open VS Code, druk `Cmd+Shift+P`, typ `Shell Command` en kies *Install 'code' command in PATH*. Daarna volg je 1d tot en met 1g.

**Terminal op een Mac**

```bash
brew install --cask visual-studio-code docker-desktop
brew install git
```

## Stap 2 · De oefenrepo ophalen (5 minuten)

Deze instructies staan als `SETUP.md` in de oefenrepo; je trainer stuurde je die link. De **oefenrepo** is de repo waarin dat bestand staat. Haal de URL om te klonen zo op: in GitHub klik je bovenaan op de naam van de repo en dan op de groene knop **Code** → **HTTPS** → kopieer; in Azure DevOps kies je **Repos** en dan **Clone** rechtsboven.

Open **PowerShell**. Kopieer de drie regels hieronder, vervang `<URL-van-de-repo>` door die URL, en voer ze uit:

**PowerShell**

```powershell
New-Item -ItemType Directory -Force C:\training | Out-Null
cd C:\training
git clone --config core.autocrlf=false <URL-van-de-repo> boma-mfg
```

**Terminal op een Mac**

```bash
mkdir -p ~/training
cd ~/training
git clone <URL-van-de-repo> boma-mfg
```

|  | Repo in GitHub | Repo in Azure DevOps |
| --- | --- | --- |
| Zo ziet de URL eruit | `https://github.com/<organisatie>/<repo>.git` | `https://dev.azure.com/<organisatie>/<project>/_git/<repo>` |
| Bij het klonen | Een venster vraagt je aan te melden: kies *Sign in with your browser* en meld je aan bij GitHub. | Een venster vraagt je aan te melden: gebruik je Microsoft-werkaccount. |
| Copilot | Hetzelfde GitHub-account | Het GitHub-account met Copilot-licentie uit 1g. Dat staat los van je aanmelding bij Azure DevOps. |

Controleer daarna, in dezelfde PowerShell:

**PowerShell**

```powershell
git -C C:\training\boma-mfg tag
```

Je ziet een lijst met namen als `solution/context` en `start/context`: de startpunten en referentieoplossingen van de oefeningen. Is de lijst leeg, dan is het niet de oefenrepo; controleer de URL of vraag ze aan je trainer.

> **Niet doen**
>
> Typ zelf geen `git init` en kopieer geen mappen met de hand. Dan heb je een repo zonder de startpunten van de oefeningen.

## Stap 3 · De oefenrepo openen in de dev container (10 tot 20 minuten)

1. Kijk of **Docker Desktop** draait: linksonder in Docker Desktop staat *Engine running* (1c).
2. Open de repo in VS Code. Voer uit in **PowerShell**:

**PowerShell**

```powershell
code C:\training\boma-mfg
```

3. Vraagt VS Code *Do you trust the authors of the files in this folder?*, klik dan **Yes, I trust the authors**.
4. Rechtsonder verschijnt de melding *Folder contains a Dev Container configuration file*. Klik **Reopen in Container**. Zie je ze niet: druk `F1`, typ `Reopen in Container` en kies **Dev Containers: Reopen in Container**.
5. VS Code bouwt de container. Klik rechtsonder op *Starting Dev Container (show log)* om de voortgang te zien. De eerste keer duurt dat **10 tot 20 minuten** (ongeveer 2 GB downloaden); daarna start hij in enkele seconden.
6. De container is klaar als linksonder in VS Code **Dev Container: boma-mfg** staat.
7. Open de terminal in de container: menu **Terminal → New Terminal**. Onderaan opent een terminal met een prompt die `/workspaces/boma-mfg` bevat. Alle commando's van stap 4 en van de oefeningen typ je hier, niet in PowerShell.

> **Wat zit er in de container?**
>
> VS Code bouwt de container uit `.devcontainer/Dockerfile`: Python 3.13, Java 21 (nodig voor Spark), Git en Make, plus PySpark 4.1.1, Delta, pytest, ruff, sqlfluff en PyYAML, de MCP-bibliotheek voor Python, en Node.js 22 met de Fabric MCP Server 1.8.0 en de Copilot CLI. De extensies voor Copilot, Python en Ruff installeren automatisch in de container.

## Stap 4 · Controleren dat alles werkt (10 minuten)

Alles in deze stap gebeurt in de **terminal in de container** (stap 3, punt 7).

**4a. Code en tests controleren.**

**Terminal in de container**

```bash
make check
```

De allereerste keer duurt dit enkele minuten. Onderaan zie je `passed`, zonder `failed` of `error`.

**4b. De keten één keer draaien.**

**Terminal in de container**

```bash
make run-local
```

Dit duurt ongeveer 80 seconden. Onderaan verschijnt een samenvatting met cijfers per week. Zien sommige weken er vreemd uit, dan is dat zo bedoeld: daar werk je tijdens de training aan.

**4c. Copilot testen.** Open Copilot Chat in VS Code met `Ctrl+Alt+I` (op een Mac `Ctrl+Cmd+I`) en stel deze vraag:

**Copilot Chat · prompt (Ask)**

```text
Welke mappen staan er in deze repo, en waarvoor dient elke map?
```

Krijg je een antwoord, dan werkt je Copilot-licentie.

**4d. Aanmelden in de Copilot CLI.** Oefening 3 doe je volledig in de Copilot CLI, en ook later gebruik je hem. Hij zit in de dev container. Start hem in de terminal in de container:

**Terminal in de container**

```bash
copilot
```

De CLI vraagt of je de map vertrouwt: kies **Yes**. Typ daarna `/login`: de CLI toont een link en een code. Open de link in de browser op je laptop, plak de code en meld je aan met het GitHub-account dat je Copilot-licentie heeft. Sluit af met `/exit`.

> **Klaar als**
>
> `make check` eindigt zonder fouten, `make run-local` toont de samenvatting, Copilot Chat antwoordt, en je bent aangemeld in de Copilot CLI. Laat dat aan je trainer weten vóór de dag. Lukt iets niet, kijk dan hieronder bij *Als het misgaat*, of stuur je trainer een screenshot van de foutmelding.

## Tijdens de oefeningen

Alle commando's hieronder typ je in de **terminal in de container**.

**Een oefening starten.** Elke oefening begint vanaf een eigen startpunt. Voor de eerste oefening:

**Terminal in de container**

```bash
git switch -c werk-context start/context
```

Git antwoordt `Switched to a new branch 'werk-context'`. Het startcommando van elke oefening:

| Oefening | Startcommando |
| --- | --- |
| 1 · Context engineering | `git switch -c werk-context start/context` |
| 2 · Debuggen | `git switch -c werk-debug start/debug` |
| 3 · Refactoren | `git switch -c werk-refactor start/refactor` |
| 4 · Testen | `git switch -c werk-testing start/testing` |
| 5 · Documentatie | `git switch -c werk-docs start/docs` |
| 6 · Skills | `git switch -c werk-skills start/skills` |
| 7 · Agents en hooks | `git switch -c werk-agents start/agents` |
| 8 · Eigen tools en orchestratie | `git switch -c werk-orchestration start/orchestration` |
| Demo 1 · Van issue tot Fabric (meekijken, of achteraf zelf) | `git switch -c werk-demo start/demo` |
| Demo 2 · Security & governance | Geen eigen startpunt: je kijkt mee op de repo van de demo |
| 9 · Semantisch model (optioneel) | `git switch -c werk-powerbi start/powerbi` |

**Je werk bewaren voor je een volgende oefening start.** Weigert `git switch` omdat je nog wijzigingen hebt, bewaar ze dan eerst:

**Terminal in de container**

```bash
git add -A
git commit -m "Mijn werk"
```

**Handige commando's.**

**Terminal in de container**

```bash
make check
make run-local
python tools/query.py "SHOW TABLES"
```

- `make check` controleert de code (ruff) en draait de tests (pytest).
- `make run-local` draait de hele keten: Bronze, Silver en Gold.
- `python tools/query.py "..."` voert één SQL-vraag uit op de lokale tabellen. Vervang `SHOW TABLES` door je eigen vraag.

**Vergelijken met de referentieoplossing.** Na een oefening leg je je werk naast de referentie, bijvoorbeeld voor de eerste oefening:

**Terminal in de container**

```bash
git diff solution/context --stat
```

**Een oefening opnieuw doen.** Start een nieuwe branch van hetzelfde startpunt:

**Terminal in de container**

```bash
git switch -c werk-context-2 start/context
```

## Als het misgaat

| Symptoom | Oorzaak en oplossing |
| --- | --- |
| `winget` wordt niet gevonden | Installeer *App Installer* uit de Microsoft Store, of download de installers van de websites (stap 1b). |
| `code` of `git` wordt niet gevonden | Open een **nieuwe** PowerShell: een venster dat al open was vóór de installatie, kent de nieuwe programma's niet. |
| “Cannot connect to the Docker daemon” of `docker run` faalt | Docker Desktop draait niet. Start het (stap 1c) en wacht op *Engine running*. Blijft het mislukken, controleer dan WSL met het eerste commando onder deze tabel en herhaal stap 1a. |
| *Reopen in Container* verschijnt niet | De extensie Dev Containers ontbreekt (stap 1e), of je opende de verkeerde map. Open `C:\training\boma-mfg`: de map waarin `.devcontainer` staat. |
| `fatal: not a git repository` | Je typt in de verkeerde map of het verkeerde venster. Gebruik de terminal in de container (stap 3, punt 7). |
| `fatal: invalid reference: start/context` | Je repo heeft de startpunten niet. Controleer met `git tag`. Is de lijst leeg, kloon dan opnieuw met de URL van je trainer (stap 2). |
| `detected dubious ownership` in de container | Voer eenmalig het tweede commando onder deze tabel uit in de terminal in de container, en probeer daarna opnieuw. |
| Bouwen blijft hangen of faalt met een netwerkfout | Meestal een proxy of firewall. Een proxy die TLS openbreekt, is de vaakst voorkomende oorzaak. Meldt de log `certificate verify failed` of `self-signed certificate in certificate chain`, zie dan *Certificaatfouten achter een bedrijfsproxy* hieronder. |
| De eerste `make run-local` faalt bij het downloaden van pakketten | Spark haalt de Delta-onderdelen op van het internet. Controleer de verbinding en probeer opnieuw. |
| Out-of-memory of een zeer trage run | Sluit andere zware programma's. Geef Docker meer geheugen: Docker Desktop → *Settings* → *Resources*. Met WSL 2 regel je dat in het bestand `.wslconfig` in je gebruikersmap; vraag hulp aan je trainer. |
| Copilot Chat vraagt om aan te melden of zegt dat er geen toegang is | Je bent aangemeld met een account zonder Copilot-licentie, of de organisatie heeft Copilot nog niet aangezet. Klik linksonder op het profielicoon en controleer het account (stap 1g). Klopt het, meld het dan aan je trainer. |

**PowerShell · WSL controleren**

```powershell
wsl --status
```

**Terminal in de container · dubious ownership**

```bash
git config --global --add safe.directory /workspaces/boma-mfg
```

Breekt een bedrijfsproxy je downloads, zie dan het onderdeel hieronder. Werk je later met agents, MCP-servers of Spark op je eigen Fabric-werkruimte, kijk dan bij De case: op je eigen werkruimte.

## Als het misgaat · Certificaatfouten achter een bedrijfsproxy

**Symptoom.** De browser en Copilot Chat werken, maar downloads falen. Typische meldingen: `SSL: CERTIFICATE_VERIFY_FAILED`, `self-signed certificate in certificate chain` of `unable to get local issuer certificate` (pip, Python), `SELF_SIGNED_CERT_IN_CHAIN` of `UNABLE_TO_GET_ISSUER_CERT_LOCALLY` (npm, npx), `PKIX path building failed` (Java, bijvoorbeeld Spark die de Delta-onderdelen ophaalt). Het bouwen van de dev container faalt dan in een stap met `pip install` of `npm install`, en een MCP-server die via `npx` of `uvx` start, komt niet op.

**Oorzaak.** Een proxy met TLS-inspectie breekt elke HTTPS-verbinding open en tekent ze opnieuw met een eigen rootcertificaat van de organisatie. IT rolt dat certificaat uit in de Windows-certificaatstore, dus Windows, de browser en VS Code vertrouwen het. Python (de certifi-bundel), Node.js, Java en het Linux-systeem in de container hebben elk hun eigen lijst met vertrouwde certificaten, en daar staat het niet in.

**Wat je doet.** Zet de controle niet uit (`--trusted-host`, `strict-ssl=false`, `NODE_TLS_REJECT_UNAUTHORIZED=0`): dan vertrouw je elke tussenpersoon. Laat de tools het bedrijfscertificaat vertrouwen:

1. Zoek de naam van het rootcertificaat: klik in de browser op het slotje van een willekeurige HTTPS-site → certificaat → het bovenste certificaat in de keten. Achter de proxy is dat het certificaat van de organisatie, niet van een publieke uitgever.
2. Exporteer het uit de Windows-certificaatstore als PEM-bestand (tekst met `BEGIN CERTIFICATE`), bijvoorbeeld met de PowerShell hieronder.
3. In de dev container: zet het bestand naast de `Dockerfile` in `.devcontainer/` en voeg de regels hieronder toe, direct na de regel `FROM python:...`, vóór de installaties. Debian neemt het certificaat op in de systeembundel (en daarmee ook in de Java-truststore die bij de installatie van Java wordt opgebouwd); de omgevingsvariabelen wijzen Node.js en Python naar dezelfde bundel. Daarna F1 → *Dev Containers: Rebuild Container*.
4. Op de laptop zelf (tools buiten de container): `NODE_EXTRA_CA_CERTS` voegt het certificaat toe aan Node.js. `REQUESTS_CA_BUNDLE`, `SSL_CERT_FILE` en `pip config set global.cert` *vervangen* de standaardbundel; wijs ze dus naar een bundel met de publieke certificaten én dat van de organisatie, niet naar het losse certificaat. `uvx` volgt `SSL_CERT_FILE`, of gebruikt met `UV_NATIVE_TLS=1` de Windows-store.

**PowerShell op de laptop · certificaat exporteren**

```powershell
$cert = Get-ChildItem Cert:\LocalMachine\Root, Cert:\CurrentUser\Root | Where-Object Subject -like "*<naam van het rootcertificaat>*" | Select-Object -First 1
$pem = "-----BEGIN CERTIFICATE-----`n" + [Convert]::ToBase64String($cert.RawData, "InsertLineBreaks") + "`n-----END CERTIFICATE-----`n"
[IO.File]::WriteAllText("$PWD\corp-root-ca.crt", $pem.Replace("`r`n", "`n"))
```

**.devcontainer/Dockerfile · na de regel FROM python:...**

```dockerfile
COPY corp-root-ca.crt /usr/local/share/ca-certificates/corp-root-ca.crt
RUN update-ca-certificates
ENV NODE_EXTRA_CA_CERTS=/usr/local/share/ca-certificates/corp-root-ca.crt \
    REQUESTS_CA_BUNDLE=/etc/ssl/certs/ca-certificates.crt \
    SSL_CERT_FILE=/etc/ssl/certs/ca-certificates.crt \
    PIP_CERT=/etc/ssl/certs/ca-certificates.crt
```

**PowerShell op de laptop · bundel en variabelen**

```powershell
New-Item -ItemType Directory -Force C:\certs | Out-Null
Copy-Item .\corp-root-ca.crt C:\certs\
Get-Content (python -m certifi), C:\certs\corp-root-ca.crt | Set-Content C:\certs\ca-bundle.pem
setx NODE_EXTRA_CA_CERTS C:\certs\corp-root-ca.crt
setx REQUESTS_CA_BUNDLE C:\certs\ca-bundle.pem
setx SSL_CERT_FILE C:\certs\ca-bundle.pem
pip config set global.cert C:\certs\ca-bundle.pem
```

> **Goed om te weten**
>
> Een rootcertificaat is geen geheim, maar wel eigen aan jullie netwerk. Zet het in de repo van de organisatie als iedereen achter dezelfde proxy werkt; anders alleen in je eigen kopie. Docker Desktop vertrouwt de certificaten uit de Windows-store voor het ophalen van images; bij Rancher Desktop of Podman Desktop kan de engine zelf het certificaat ook nodig hebben (zie hun documentatie). `setx` geldt pas in nieuwe vensters: herstart VS Code.
