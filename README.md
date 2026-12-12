# InnerForge

InnerForge is a full-stack hardware reverse-engineering and structural alignment platform covering 48 objects across automobiles, aviation, military systems, engines, mechanical machinery, and everyday electronics.

## Core Architecture
- Java HTTP Gateway (java_backend/InnerForgeServer.java): Serves static web assets on port 8080 and proxies REST API calls to the Python microservice.
- Python + Flask API (python_service/app.py): Query normalization, alias/fuzzy matching (models/km.py), full CRUD, material reverse-lookup, analytics, and search logging.
- SQLite Database (python_service/innerforge.db): Stores 48 objects, 200+ mapped parts, material matrices, industrial manufacturing pipelines, and alignment sequences.
- Offline-Capable PWA Frontend (frontend/): Vanilla HTML, CSS, and JavaScript with guided Download-then-Install app flow and mobile bottom navigation.

## Key Features
- Interactive 3D Volumetric Cutaway with orbit drag, scroll/pinch zoom, double-click assemble, and Complete & Remove Layer workflow.
- Inter-Layer Alignment Guide explaining how each layer physically aligns and locks onto adjacent layers.
- Material Science Lab with 10 industrial alloys, 5-axis radar charts, real material photos, and cross-object lookup.
- What-If Material Swap Simulator for live weight, strength-to-weight, thermal ceiling, and cost trade-offs.
- Printable Engineering Spec Sheets with scannable QR codes, Ctrl+K Command Palette, and Offline Lite Mode.

## Quick Start
Run locally with:
    python run.py

Then open http://localhost:8080 and verify all endpoints with:
    .\test_all.ps1