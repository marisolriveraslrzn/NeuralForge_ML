# OmniQuant AI — Connected Research Terminal

> **Repositorio Privado** · Arquitectura visual y simulación de bucle de investigación cuantitativa en tiempo real.

## Descripción General

**OmniQuant AI Terminal** es una interfaz de monitoreo unificado diseñada para eliminar la fragmentación en el análisis de mercados. En lugar de presentar indicadores aislados en múltiples pestañas, la terminal organiza seis dimensiones críticas alrededor de un **bucle central de investigación (*Central Research Loop*)**, conectando el origen de la atención con la ejecución final.

---

## Arquitectura del Sistema (6 Nodos)

| Nodo | Módulo | Función Analítica | Métrica / Salida Visual |
| :--- | :--- | :--- | :--- |
| **N01** | `omni.scanner` | **Discovery:** Detección temprana de anomalías de atención y velocidad de volumen. | Radar de escaneo y *Attention Velocity* (`15m`). |
| **N02** | `omni.momentum` | **Trend:** Validación de régimen de tendencia y alineación multi-temporal. | Serie temporal continua y confirmación de ruptura. |
| **N03** | `omni.orderbook` | **Liquidity:** Evaluación de profundidad del libro de órdenes y absorción de liquidez. | Desbalance *Bid/Ask* y estimación de *slippage*. |
| **N04** | `omni.onchain` | **Wallet Flow:** Rastreo de acumulación en clústeres de billeteras de alta convicción. | Mapa de calor (*heatmap*) de actividad por clúster. |
| **N05** | `omni.graph` | **Social Pulse:** Mapeo topológico de narrativas y detección de tráfico orgánico. | Grafo dinámico de nodos, aristas y saltos (*hops*). |
| **N06** | `omni.router` | **Execution:** Enrutamiento algorítmico (TWAP / Split) tras validar los 5 nodos previos. | Línea de *checkpoints* verificados (`6/6`). |

---

## Requisitos e Instalación

* **Python:** `3.10` o superior.
* **Dependencias externas:** Ninguna (utiliza exclusivamente la biblioteca estándar de Python: `http.server`, `socketserver`, `webbrowser`, `threading`).

### Ejecución Local

```bash
cd D:\QuantTerminal
py app.py
