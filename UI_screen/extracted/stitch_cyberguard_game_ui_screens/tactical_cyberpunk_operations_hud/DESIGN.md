---
name: Tactical Cyberpunk Operations HUD
colors:
  surface: '#0c1322'
  surface-dim: '#0c1322'
  surface-bright: '#32394a'
  surface-container-lowest: '#070e1d'
  surface-container-low: '#151b2b'
  surface-container: '#191f2f'
  surface-container-high: '#232a3a'
  surface-container-highest: '#2e3545'
  on-surface: '#dce2f8'
  on-surface-variant: '#bbc9cf'
  inverse-surface: '#dce2f8'
  inverse-on-surface: '#293041'
  outline: '#859398'
  outline-variant: '#3c494e'
  surface-tint: '#3cd7ff'
  primary: '#a8e8ff'
  on-primary: '#003642'
  primary-container: '#00d4ff'
  on-primary-container: '#00586b'
  inverse-primary: '#00677e'
  secondary: '#aec6ff'
  on-secondary: '#002e6a'
  secondary-container: '#4e8eff'
  on-secondary-container: '#00275d'
  tertiary: '#ffd5d7'
  on-tertiary: '#67001f'
  tertiary-container: '#ffadb5'
  on-tertiary-container: '#a30036'
  error: '#ffb4ab'
  on-error: '#690005'
  error-container: '#93000a'
  on-error-container: '#ffdad6'
  primary-fixed: '#b4ebff'
  primary-fixed-dim: '#3cd7ff'
  on-primary-fixed: '#001f27'
  on-primary-fixed-variant: '#004e5f'
  secondary-fixed: '#d8e2ff'
  secondary-fixed-dim: '#aec6ff'
  on-secondary-fixed: '#001a42'
  on-secondary-fixed-variant: '#004396'
  tertiary-fixed: '#ffdadc'
  tertiary-fixed-dim: '#ffb2b9'
  on-tertiary-fixed: '#400010'
  on-tertiary-fixed-variant: '#91002f'
  background: '#0c1322'
  on-background: '#dce2f8'
  surface-variant: '#2e3545'
typography:
  display-reticle:
    fontFamily: Space Grotesk
    fontSize: 32px
    fontWeight: '700'
    lineHeight: 40px
    letterSpacing: 0.08em
  headline-panel:
    fontFamily: Space Grotesk
    fontSize: 22px
    fontWeight: '700'
    lineHeight: 28px
    letterSpacing: 0.05em
  headline-sub:
    fontFamily: Space Grotesk
    fontSize: 16px
    fontWeight: '600'
    lineHeight: 22px
    letterSpacing: 0.04em
  body-default:
    fontFamily: Be Vietnam Pro
    fontSize: 14px
    fontWeight: '400'
    lineHeight: 22px
    letterSpacing: 0.01em
  body-bold:
    fontFamily: Be Vietnam Pro
    fontSize: 14px
    fontWeight: '600'
    lineHeight: 22px
    letterSpacing: 0.01em
  body-compact:
    fontFamily: Be Vietnam Pro
    fontSize: 12px
    fontWeight: '400'
    lineHeight: 18px
    letterSpacing: 0.01em
  telemetry-readout:
    fontFamily: Space Mono
    fontSize: 13px
    fontWeight: '700'
    lineHeight: 18px
    letterSpacing: 0.06em
  telemetry-micro:
    fontFamily: Space Mono
    fontSize: 10px
    fontWeight: '400'
    lineHeight: 14px
    letterSpacing: 0.1em
  badge-label:
    fontFamily: Space Grotesk
    fontSize: 11px
    fontWeight: '700'
    lineHeight: 14px
    letterSpacing: 0.12em
spacing:
  gutter: 16px
  margin: 24px
  space-xs: 4px
  space-sm: 8px
  space-md: 16px
  space-lg: 24px
  space-xl: 32px
---

## Brand & Style
The design system establishes a militarized, high-stakes tactical operations dashboard tailored for a 2D cybersecurity simulation game. It balances the urgency of frontline network warfare with surgical operational clarity. The UI evokes clinical control under active digital threat, transforming complex cybersecurity protocols into immediate tactical feedback.

The aesthetic fuses **Military Brutalism** and **Tactical Cyberpunk Glass/Reticle HUD**:
- **Pure 2D Pixel-Conscious Geometry**: Hard 45-degree chamfers, hexagonal node lattices, modular sub-panels, and precision coordinate tick marks optimized for explicit Pygame CE surface rendering and 9-slice blitting.
- **Instrument-Grade Scanlines & Overlays**: Low-opacity horizontal CRT rasterization lines, grid intersections, and dynamic targeting brackets provide physical depth without visual clutter.
- **Diagnostics First**: Telemetry streams, signal latency, throughput gauges, and firewall integrity nodes take precedence over decorative filler.
- **Localization Integration**: Engineered for full Vietnamese diacritic support without line clipping, leveraging wide vertical clearance and explicit line-height buffers.

## Colors
The color palette operates on a high-contrast dark radar spectrum, utilizing extreme luminescence separation between the subterranean navy canvas and high-voltage phosphor accents.

### Surface Tiers
- **Void Base (`#080F1E`)**: Primary canvas, screen background, deep terminal depth.
- **Panel Surface (`#0B1528`)**: Floating operational windows, node cluster containment, telemetry drawers.
- **Active Structural Surface (`#0E1B33`)**: High-priority modules, terminal headers, engaged button states.

### Signal & Alert System
- **Tactical Cyan (`#00D4FF`)**: Primary visual vector. Used for interactive reticles, selected perimeter nodes, telemetry paths, and system health status readouts.
- **Signal Blue (`#1D7AFC`)**: Secondary routing, active packet transfer visualizers, unselected interactive framing.
- **Threat Critical Pink/Red (`#FF4069`)**: Malicious intrusion, buffer overflow, system breach alerts, denial-of-service alerts.
- **Integrity Verified Green (`#00F59B`)**: Intact encryption nodes, operational firewalls, secure subnet channels.
- **Vector Warning Amber (`#FFB703`)**: Unauthenticated access, firewall stress, degraded node warnings.

### Alpha Compositing & Scanlines
- **Border Quiescent**: `rgba(0, 212, 255, 0.25)` for dormant panel outlines and spatial grid matrices.
- **Border Engaged**: `rgba(0, 212, 255, 0.80)` with 4px external bloom for focused elements.
- **Raster Scanline Layer**: Alternate odd-pixel rows with `rgba(8, 15, 30, 0.35)` to create CRT terminal density across the 1280x720 canvas.

## Typography
Typography is separated into tactical status headers, legible localized prose, and monospaced telemetry feeds.

- **Primary Localized Display & Content**: `Be Vietnam Pro` handles descriptive briefings, localized Vietnamese interfaces, dialog sequences, and security incident descriptions. Its deep tone-mark shaping prevents diacritic truncation against tight horizontal panel bounds.
- **Architectural Structural Headers**: `Space Grotesk` drives high-level HUD identifiers, panel classifications, and status alerts with wide kerning and high x-height geometric authority.
- **Hex/Telemetry Readouts**: `Space Mono` governs dynamic coordinates, IP blocks, hash registers, bandwidth monitors, and memory allocations, ensuring strict character-width consistency to eliminate HUD jitter during active numerical calculations.

## Layout & Spacing
The operational viewport is locked to a fixed 16:9 aspect ratio at a native target of **1280x720 pixels**, optimized for integer coordinate scaling and blit-mapped screen regions.

### Screen Layout Geometry
- **Outer Tactical Safe Margin**: 24px encompassing the screen boundary to accommodate bezel indicators, operational phase tags, and threat level warning brackets.
- **Top Status Ribbon (Height: 48px)**: System uptime, localized operation title, global security index, threat condition level (DEFCON scale).
- **Core Staging Area (Remaining Height: 584px, Divided 3 Columns)**:
  - *Left Vector (Width: 280px)*: Threat intelligence log, active port scans, network topology nodes.
  - *Center Arena (Width: 640px)*: Interactive 2D cybersecurity grid, hexagonal subnet nodes, network packet lanes, intrusion vectors.
  - *Right Vector (Width: 284px)*: Defense payload actions, firewall throttle sliders, memory stack, selected node diagnostic specs.
- **Bottom Command Buffer (Height: 40px)**: Command input, execution hotkey cheatsheets, rapid deployment chips.

### Grid & Coordinate Precision
All spacing increments adhere to strict 4px/8px increments to maintain visual clarity without subpixel interpolation issues in 2D engine blitting routines.

## Elevation & Depth
Depth does not use standard diffused drop shadows, which conflict with tactical HUD aesthetics. Depth is established through **Luminescent Layering, Corner Chamfer Brackets, and Scanline Alpha Density**:

1. **Backdrop Grid**: `080F1E` filled with a subtle 32x32 pixel orthogonal grid lines rendered in `rgba(0, 212, 255, 0.04)`.
2. **Standard Deck (Elevation 1)**: Sub-panels utilize `#0B1528` with a 1px solid border at `rgba(0, 212, 255, 0.25)`.
3. **Engaged / Active Window (Elevation 2)**: Floating operational panels introduce a dual-stroke profile: 1px outer line `rgba(0, 212, 255, 0.80)` with an interior inset line of 1px at `rgba(0, 212, 255, 0.15)` offset by 2px. High-intensity 45-degree corner ticks emphasize depth.
4. **Threat Vector Focus (Elevation 3 - Breach Mode)**: Panel headers shift base color to `#0E1B33` with primary border transitions to `#FF4069`, framed by dynamic pulsing reticle crosshairs at its bounding box vertices.

## Shapes
The design uses an angular, geometric visual style. Strict zero-radius rectangular hulls are modified exclusively through **45-degree chamfers and hexagonal facets**:

- **Corner Geometry**: Standard UI cards feature a `6px` or `12px` diagonal chamfer (cut corner) on the top-left and bottom-right edges, communicating reinforced hardware panels.
- **Button Framing**: Tactical action triggers use reciprocal cuts (top-right and bottom-left chamfered by 8px).
- **Subnet Nodes**: Hexagonal regular polygons (radius: 18px to 32px) for network hubs, routers, and encryption locks.
- **Reticle Indicators**: L-shaped brackets (8px arm length, 2px stroke) framing important diagnostic data points.

## Components

### Tactical Buttons
- **Default State**: Surface fill `#0E1B33`, 1px border `rgba(0, 212, 255, 0.40)`. 8px angled chamfer on top-right. Text centered in `Space Grotesk Bold`, uppercase, with an 8px square prefix indicator.
- **Hover/Selected**: Background flash to `#00D4FF`, text color switches to `#080F1E`. Inset scanline overlay becomes visible. Outer glow simulated via an external 2px border rendered at `rgba(0, 212, 255, 0.90)`.
- **Destructive/Emergency**: Border `#FF4069`, text `#FF4069`, flashing background `rgba(255, 64, 105, 0.15)`.

### Operational Telemetry Chips & Badges
- **Status Pills**: Compact rectangular chips with 4px chamfers. 
  - *SECURE*: Fill `rgba(0, 245, 155, 0.12)`, border 1px `#00F59B`, text `#00F59B` (`badge-label`).
  - *BREACH*: Fill `rgba(255, 64, 105, 0.15)`, border 1px `#FF4069`, text `#FF4069` (`badge-label`).
  - *MONITOR*: Fill `rgba(255, 183, 3, 0.12)`, border 1px `#FFB703`, text `#FFB703` (`badge-label`).
- Telemetry tags feature a leading 4px static pixel status dot.

### Terminal Lists & Event Logs
- Alternating zebra rows of `rgba(11, 21, 40, 0.60)` and `rgba(14, 27, 51, 0.60)`.
- Left accent rail: 2px wide vertical timeline marker.
- Left-aligned timestamp in `Space Mono` (`#00D4FF`), followed by severity flag and localized incident description in `Be Vietnam Pro`.

### Tactical Checkboxes & Toggles
- **Checkbox**: Hexagonal or 45-degree angled square housing (16x16px). Unchecked: border `rgba(0, 212, 255, 0.30)`, background `#080F1E`. Checked: solid inner diamond fill `#00D4FF` with an audible HUD-styled tick border.
- **Toggle Rail**: Stepped slide track (width: 44px, height: 18px) with a segmented dual-block slider that snaps between states with an intense cyan or red terminal backlight.

### Input Fields & Terminal Consoles
- Surface fill `#080F1E` recessed into parent panel. Bottom border 2px `#00D4FF`, left border 1px `rgba(0, 212, 255, 0.30)`.
- Persistent command-line prefix `root@cyberguard:~# ` in `Space Mono` muted cyan (`rgba(0, 212, 255, 0.60)`).
- Block caret (width: 8px, height: 14px) blinking at 1.5Hz in solid `#00D4FF`.

### Network Node Cards & Diagnostic HUD
- Specialized tactical container for network topology inspection.
- Header bars with micro coordinate metadata (`[SEC-04 // NODE-ACTIVE]`).
- Corner bracket ticks rendered at all four canvas boundaries.
- Integrated bandwidth and threat level progress bars: Segmented discrete meters (10 to 20 tick blocks) instead of smooth continuous sliders, referencing hardware level-meters.