# TSOFT DESIGN SYSTEM v1.0
## Guía Corporativa Consolidada

> Documento consolidado a partir de documentación interna localizada. Incluye elementos documentados y recomendaciones explícitamente identificadas como tales.

---

# 1. ADN VISUAL

## Posicionamiento

TSoft comunica:

- Tecnología empresarial
- Profesionalismo
- Confiabilidad
- Innovación
- Cercanía al negocio

La identidad visual se apoya en:

- Navy corporativo
- Rojo TSoft
- Amplio uso de espacios blancos
- Diseño limpio orientado a servicios B2B

---

# 2. PALETA OFICIAL

| Token | HEX | Uso |
|---------|---------|---------|
| Navy Primary | #0D1B3E | Fondos principales |
| Navy Secondary | #122050 | Variantes |
| TSoft Red | #C8102E | CTA, highlights |
| Red Dark | #A00D24 | Hover |
| White | #FFFFFF | Cards, superficies |
| Light Background | #F0F2F5 | Fondo general |
| Border | #D8DCE3 | Líneas |
| Body Text | #2E3A52 | Texto |
| Muted Text | #7A8599 | Secundario |

---

# 3. SEMÁNTICA DE COLORES

## Primario

```css
Primary = #0D1B3E
```

Usar para:
- Header
- Navegación
- Sidebar
- Footer
- Portadas

## Accent

```css
Accent = #C8102E
```

Usar para:
- Botones principales
- Links activos
- Estados destacados
- Badges

## Neutros

```css
Background = #F0F2F5
Surface = #FFFFFF
```

---

# 4. TIPOGRAFÍA

## Sistema actual documentado

Fuente principal:

```text
Calibri
```

Fuente de código:

```text
Courier New
Consolas
```

## Sistema histórico encontrado

- Roboto
- Roboto Slab
- Nunito Sans
- Roboto Slab Italic

---

# 5. ESCALA TIPOGRÁFICA

| Elemento | Tamaño |
|-----------|---------|
| H1 | 52–56 px |
| H2 | 36–44 px |
| H3 | 20–24 px |
| Body | 11–13 px |
| Secondary | 9–11 px |
| Stats | 32–52 px |

---

# 6. ESPACIADO

Escala recomendada:

```text
8
16
24
32
48
64
```

---

# 7. SISTEMA DE SUPERFICIES

## Background

```css
#F0F2F5
```

## Card

```css
background: #FFFFFF;
border: #D8DCE3;
```

## Featured Card

```css
background: #0D1B3E;
header: #C8102E;
```

---

# 8. BOTONES

## Primary

```css
background: #C8102E;
color: white;
```

## Secondary

```css
background: white;
border: 1px solid #0D1B3E;
color: #0D1B3E;
```

## Ghost

```css
background: transparent;
```

---

# 9. TARJETAS (CARDS)

## Standard Card

```css
background: white;
border: #D8DCE3;
```

Acento lateral:

```css
width: 4px;
color: #C8102E;
```

---

# 10. LAYOUTS CORPORATIVOS

## Grid Agenda

- 2 columnas
- 2 filas
- Máximo 4 cards

## Layout Comparativo

- 3 columnas iguales

## Timeline

- Vertical
- 4 etapas
- Círculos numerados

---

# 11. ICONOGRAFÍA

Recomendación:

- Material Symbols
- Font Awesome

Estilo:

- Minimalista
- Sin efectos 3D
- Consistencia corporativa

---

# 12. COMPONENTES A NORMALIZAR

### Inputs

- TextField
- Select
- MultiSelect
- TextArea

### Navegación

- Top Bar
- Side Navigation
- Breadcrumb

### Feedback

- Alert
- Toast
- Modal
- Dialog

### Datos

- Table
- DataGrid
- KPI Card
- Charts

### Mobile

- Bottom Navigation
- Floating Action Button
- Sheets

---

# 13. ACCESIBILIDAD

Objetivo recomendado:

```text
WCAG 2.1 AA
```

- Contraste mínimo 4.5:1
- Navegación por teclado
- Labels accesibles
- Focus visible

---

# 14. TOKENS PARA REACT / REACT NATIVE

```ts
export const colors = {
  navy: '#0D1B3E',
  navy2: '#122050',
  red: '#C8102E',
  redDark: '#A00D24',
  white: '#FFFFFF',
  bg: '#F0F2F5',
  border: '#D8DCE3',
  text: '#2E3A52',
  muted: '#7A8599',
};
```

---

# 15. REGLAS DE ORO TSOFT

1. Predominio del Navy.
2. El Rojo sólo como acento.
3. Espacios amplios.
4. Poco texto por bloque.
5. Cards limpias.
6. Sin gradientes agresivos.
7. Sin sombras pesadas.
8. Diseño profesional B2B.
9. Consistencia visual entre web, mobile y PPT.
10. Menos es más.
