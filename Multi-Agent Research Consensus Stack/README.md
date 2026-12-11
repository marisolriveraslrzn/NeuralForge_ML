# Multi-Agent Research Consensus Stack

> Visualización interactiva de arquitectura multi-agente diseñada para coordinar cinco roles especializados alrededor de una misma pregunta de investigación, resolviendo desacuerdos antes de la ejecución.

---

## ¿De qué trata este proyecto?

La mayoría de los sistemas de análisis fallan mucho antes de tomar una decisión porque sus herramientas o modelos trabajan de forma aislada y se contradicen entre sí. En lugar de pedirle todo a un único modelo monolítico, **OmniQuant AI** estructura el razonamiento en un **equipo de cinco roles especializados** que debaten, validan y acotan cada hipótesis en tiempo real:

1. **Plan (`plan/`):** Define una hipótesis falsable y establece límites de riesgo claros.
2. **Retrieve (`retrieve/`):** Recopila evidencia relevante filtrando el ruido estadístico.
3. **Test (`test/`):** Desafía activamente las suposiciones mediante pruebas de estrés y escenarios adversarios.
4. **Review (`review/`):** Audita el proceso para detectar puntos ciegos o riesgos externos que el test pasó por alto.
5. **Execute (`execute/`):** Transforma la evidencia consensuada en una decisión acotada y verificable.

La interfaz permanece limpia y serena (*"Quiet UI"*) porque toda la fricción y el desacuerdo se resuelven en la capa de debate previa a la ejecución.

---

## Elementos y Tecnologías Utilizadas

* **Backend ligero (`Python 3.10+`):** Servidor HTTP nativo (`http.server` y `socketserver` con reutilización de sockets) sin dependencias externas de terceros.
* **Motor Gráfico Interactivo (`HTML5 Canvas 2D High-DPI`):**
  * **Grafo Orbital de Consenso (`Panel 01`):** Simulación física de clústeres orbitando alrededor del núcleo de hipótesis (`QUESTION CORE`), con enlaces cruzados de debate, paquetes de señales bidireccionales, zoom con rueda del ratón, arrastre (*pan*) y minimapa en tiempo real.
  * **Gráficos Analíticos (`Paneles 05 y 06`):** Gráfico de anillo animado (*Donut Chart*) para el porcentaje de alineación entre roles y gráfico combinado de barras/línea para métricas de estrés.
* **Interfaz Bento Grid (`CSS Grid & Flexbox`):**
  * **Inspector de Contratos (`Panel 02`):** Tarjetas interactivas por rol con efecto de escritura progresiva (*typewriter*) para visualizar parámetros y límites operativos.
  * **Matriz de Evidencia Dinámica (`Panel 03`):** Barras de señales ordenables en vivo y desglose por fuentes de datos.
  * **Consola de Debate Pre-Ejecución (`Panel 04`):** Terminal en tiempo real donde los agentes registran objeciones, mitigaciones y acuerdos.
  * **Protocolo de Decisión (`Panel 07`):** *Checklist* secuencial con barra de progreso del ciclo y controles de pausa/ejecución manual.

---

## Ejecución Local

```bash
cd D:\QuantTerminal
py app.py
