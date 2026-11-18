"""
Entrena el clasificador de gestos con muestras_gestos.csv

Uso (misma carpeta que captura_gestos.py)  [version 2: 5 gestos]:
    py -3.12 -m pip install scikit-learn joblib matplotlib numpy      (una sola vez)
    py -3.12 entrenar_gestos.py

Que hace:
  1. Lee las muestras y muestra cuantas hay por gesto y por toma.
  2. Evalua dos modelos (SVM y red neuronal simple, MLP) con validacion
     cruzada AGRUPADA POR TOMA: una toma entera nunca queda repartida entre
     entrenamiento y prueba. Asi las metricas no salen infladas por cuadros
     casi identicos.
  3. Se queda con el mejor (por F1 macro), lo entrena con todas las muestras y
     lo guarda en modelo_gestos.joblib
  4. Guarda resultados_entrenamiento.txt y matriz_confusion.png para el trabajo.
"""
import csv
import os
import time
import warnings
from collections import Counter, defaultdict

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import (ConfusionMatrixDisplay, classification_report,
                             confusion_matrix, f1_score)
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

AQUI = os.path.dirname(os.path.abspath(__file__))
CSV = os.path.join(AQUI, "muestras_gestos.csv")
MODELO_OUT = os.path.join(AQUI, "modelo_gestos.joblib")
TXT_OUT = os.path.join(AQUI, "resultados_entrenamiento.txt")
PNG_OUT = os.path.join(AQUI, "matriz_confusion.png")
SEMILLA = 42

# Aviso inofensivo de scikit-learn sobre SVC(probability=True)
warnings.filterwarnings("ignore", category=FutureWarning)


def cargar():
    tomas, gestos, X = [], [], []
    with open(CSV, newline="", encoding="utf-8") as f:
        for fila in csv.DictReader(f):
            tomas.append(int(fila["toma"]))
            gestos.append(fila["gesto"])
            X.append([float(fila[f"f{i}"]) for i in range(63)])
    return np.array(X), np.array(gestos), np.array(tomas)


def modelos():
    return {
        "SVM (RBF)": make_pipeline(StandardScaler(),
                                   SVC(C=10, gamma="scale", probability=True,
                                       class_weight="balanced", random_state=SEMILLA)),
        "MLP (64-32)": make_pipeline(StandardScaler(),
                                     MLPClassifier(hidden_layer_sizes=(64, 32), alpha=1e-3,
                                                   max_iter=2000, random_state=SEMILLA)),
    }


def main():
    X, y, grupos = cargar()
    clases = sorted(str(c) for c in set(y))
    lineas = []

    def decir(txt=""):
        print(txt)
        lineas.append(txt)

    decir(f"Muestras: {len(y)}   Tomas: {len(set(grupos))}   Clases: {clases}")
    tomas_por_clase = defaultdict(set)
    for g, t in zip(y, grupos):
        tomas_por_clase[g].add(t)
    for c in clases:
        decir(f"  {c:16s} muestras: {(y == c).sum():4d}   tomas: {len(tomas_por_clase[c])}")
    avisos = [c for c in clases if (y == c).sum() < 150 or len(tomas_por_clase[c]) < 5]
    if avisos:
        decir(f"AVISO: pocas muestras o tomas en {avisos}; los resultados pueden ser poco confiables.")

    n_splits = int(min(5, min(len(t) for t in tomas_por_clase.values())))
    if n_splits < 2:
        raise SystemExit("Hacen falta al menos 2 tomas de cada gesto para evaluar.")
    cv = StratifiedGroupKFold(n_splits=n_splits, shuffle=True, random_state=SEMILLA)
    folds = list(cv.split(X, y, groups=grupos))
    decir(f"\nValidacion cruzada agrupada por toma: {n_splits} pliegues\n")

    resultados = {}
    for nombre, modelo in modelos().items():
        pred = np.empty(len(y), dtype=object)
        accs = []
        for tr, te in folds:
            modelo.fit(X[tr], y[tr])
            pred[te] = modelo.predict(X[te])
            accs.append(float((pred[te] == y[te]).mean()))
        acc = float((pred == y).mean())
        f1m = float(f1_score(y, pred, average="macro"))
        resultados[nombre] = (acc, f1m, pred)
        decir(f"{nombre}: exactitud {acc*100:.1f}%   F1 macro {f1m*100:.1f}%   "
              f"por pliegue: {[f'{a*100:.0f}%' for a in accs]}")

    mejor = max(resultados, key=lambda n: resultados[n][1])
    decir(f"\nMejor modelo (F1 macro): {mejor}\n")
    pred = resultados[mejor][2]
    decir(classification_report(y, pred, labels=clases, zero_division=0))
    cm = confusion_matrix(y, pred, labels=clases)
    decir("Matriz de confusion (filas = gesto real, columnas = predicho):")
    decir("                 " + "".join(f"{c[:9]:>10s}" for c in clases))
    for c, fila in zip(clases, cm):
        decir(f"{c:15s}  " + "".join(f"{v:10d}" for v in fila))

    # Exactitud por toma: ayuda a encontrar tomas mal hechas
    decir("\nTomas con peor resultado (exactitud, muestras, gesto):")
    por_toma = []
    for t in sorted(set(grupos)):
        m = grupos == t
        por_toma.append((float((pred[m] == y[m]).mean()), int(m.sum()), str(y[m][0]), int(t)))
    por_toma.sort()
    for acc_t, n_t, g_t, t in por_toma[:8]:
        if acc_t < 0.9:
            confundido = Counter(pred[(grupos == t) & (pred != y)]).most_common(1)
            cual = f"  (la confunde con '{confundido[0][0]}')" if confundido else ""
            decir(f"  toma {t:3d}  {g_t:16s} {acc_t*100:5.0f}%  {n_t:3d} muestras{cual}")
    cuantas = sum(1 for a, *_ in por_toma if a < 0.9)
    decir(f"  -> {cuantas} de {len(por_toma)} tomas por debajo de 90%")

    # Modelo final con todas las muestras
    final = modelos()[mejor]
    final.fit(X, y)
    joblib.dump({"modelo": final, "clases": [str(c) for c in final.classes_], "nombre": mejor}, MODELO_OUT)

    # Latencia de una prediccion suelta (lo que pasa en vivo)
    tiempos = []
    for i in range(200):
        t0 = time.perf_counter()
        final.predict_proba(X[i % len(X)][None, :])
        tiempos.append((time.perf_counter() - t0) * 1000)
    decir(f"\nTiempo por prediccion en esta laptop: mediana {np.median(tiempos):.2f} ms, "
          f"p95 {np.percentile(tiempos, 95):.2f} ms")

    fig, ax = plt.subplots(figsize=(3.5, 3.0))
    ConfusionMatrixDisplay(cm, display_labels=[c.replace("_", " ") for c in clases]).plot(
        ax=ax, colorbar=False, cmap="Blues", xticks_rotation=40)
    ax.tick_params(labelsize=6)
    ax.set_title(f"{mejor}, validación por toma", fontsize=8)
    ax.set_xlabel("Gesto predicho")
    ax.set_ylabel("Gesto real")
    fig.tight_layout()
    fig.savefig(PNG_OUT, dpi=300)
    with open(TXT_OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(lineas) + "\n")
    print(f"\nGuardado: {MODELO_OUT}\n          {TXT_OUT}\n          {PNG_OUT}")


if __name__ == "__main__":
    main()
