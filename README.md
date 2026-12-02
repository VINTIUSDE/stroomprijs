# Stroomprijs Nederland

Webapp met de kale Nederlandse day-aheadprijzen per kwartier en per uur, inclusief vorige dagen en morgen (zodra gepubliceerd).
Te installeren op iPhone en iPad via Safari, deelknop, Zet op beginscherm.

Een GitHub Action (`.github/workflows/prijzen.yml`) haalt de prijzen op bij energy-charts (Fraunhofer ISE) en zet ze in `data/`.
GitHub Pages serveert de app vanaf de main-branch.

Bron: Bundesnetzagentur | SMARD.de via Fraunhofer ISE Energy-Charts, CC BY 4.0. Prijzen excl. btw, energiebelasting en opslag.
