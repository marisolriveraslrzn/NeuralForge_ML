# NeuralForge ML — Deep Learning Pipeline & Attention Visualizer

> **Proyecto Privado** · Visualización interactiva en tiempo real de las fases internas de entrenamiento, retropropagación (*backpropagation*) e inferencia en arquitecturas de aprendizaje profundo.

## Descripción

**NeuralForge ML** representa de forma visual e intuitiva lo que ocurre dentro de una red neuronal profunda durante un ciclo de aprendizaje (*Epoch*). En lugar de ver el entrenamiento como una caja negra que solo arroja métricas finales, esta interfaz descompone el flujo de tensores en **6 etapas conectadas alrededor de un bus sináptico**, mostrando cómo los datos se transforman en representaciones latentes, ajustan pesos mediante descenso de gradiente y convergen en inferencias precisas.

---

## Etapas del Pipeline (6 Capas)

| Etapa | Módulo | Proceso de Machine Learning | Representación Visual |
| :--- | :--- | :--- | :--- |
| **L01** | `core.tokenizer` | **Data Ingestion:** Tokenización, normalización y empaquetado de tensores por lotes (*batches*). | Escáner de matriz de tensores (`[B, Seq, Dim]`). |
| **L02** | `optim.adamw` | **Gradient Descent:** Cálculo de la función de pérdida ($\mathcal{L}$) y tasa de aprendizaje adaptativa. | Curva de convergencia de *Training Loss* en vivo. |
| **L03** | `nn.swiglu` | **Hidden Activations:** Propagación hacia adelante (*forward pass*) y activaciones no lineales por capa. | Barras dinámicas de activación neuronal y esparsidad. |
| **L04** | `autograd.engine` | **Backpropagation:** Cálculo de derivadas parciales y actualización de parámetros sinápticos ($\Delta W$). | Matriz de calor (*heatmap*) de actualización de pesos. |
| **L05** | `attn.flash2` | **Self-Attention:** Cálculo de relaciones contextuales entre tokens mediante matrices $Q, K, V$. | Grafo topológico dinámico de cabezas de atención. |
| **L06** | `eval.metrics` | **Validation & Checkpoint:** Evaluación de generalización, *perplexity* y guardado de estado. | Línea temporal de *checkpoints* verificados por *epoch*. |

---

## Ejecución Local

No requiere dependencias externas ni entornos complejos; funciona directamente con la biblioteca estándar de Python (`3.10+`):

```bash
py app.py
