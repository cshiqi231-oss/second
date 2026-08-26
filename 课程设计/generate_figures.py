# -*- coding: utf-8 -*-
"""Generate comparison figures from experiment results"""
import sys; sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd, numpy as np, os
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

FIGURES_DIR = os.path.join(os.path.dirname(__file__), 'figures')
os.makedirs(FIGURES_DIR, exist_ok=True)

# Load data
sms = pd.read_csv('results/sms_results.csv')
credit = pd.read_csv('results/credit_results.csv')
df = pd.concat([sms, credit], ignore_index=True)

FRACTIONS = [0.1, 0.25, 0.5, 1.0]

plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

# Fig 1: Accuracy vs Data Fraction
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
for ax, dataset in zip(axes, ['SMS Spam', 'German Credit']):
    sub = df[df['dataset'] == dataset]
    colors = {'TF-IDF+NB': '#3498db', 'DistilBERT': '#e74c3c',
              'Logistic Regression': '#2ecc71', 'MLP': '#e67e22'}
    for model in sub['model'].unique():
        d = sub[sub['model'] == model]
        ax.plot(d['fraction']*100, d['accuracy'], 'o-', label=model,
                color=colors.get(model, '#333'), linewidth=2, markersize=8)
    ax.set_xlabel('Training Data (%)', fontsize=12)
    ax.set_ylabel('Accuracy', fontsize=12)
    ax.set_title(dataset, fontsize=13, fontweight='bold')
    ax.legend(fontsize=9)
    ax.set_ylim(0.65, 1.05)
    ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(FIGURES_DIR, 'accuracy_vs_data.png'), dpi=150, bbox_inches='tight')
plt.close()

# Fig 2: Training Time
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
for ax, dataset in zip(axes, ['SMS Spam', 'German Credit']):
    sub = df[df['dataset'] == dataset]
    models = sub['model'].unique()
    x = np.arange(len(FRACTIONS))
    width = 0.35
    for i, model in enumerate(models):
        d = sub[sub['model'] == model]
        ax.bar(x + i*width, d['train_time'].values, width, label=model, alpha=0.85)
    ax.set_xticks(x + width/2)
    ax.set_xticklabels([f'{int(f*100)}%' for f in FRACTIONS])
    ax.set_xlabel('Training Data')
    ax.set_ylabel('Training Time (s)')
    ax.set_title(dataset, fontsize=13, fontweight='bold')
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.3, axis='y')
plt.tight_layout()
plt.savefig(os.path.join(FIGURES_DIR, 'training_time.png'), dpi=150, bbox_inches='tight')
plt.close()

# Fig 3: Model Size & Inference Time
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
models_100 = df[df['fraction'] == 1.0]
labels = [f"{r['dataset'][:8]}\n{r['model'][:12]}" for _, r in models_100.iterrows()]
colors = ['#3498db' if 'TF' in m or 'Logistic' in m else '#e74c3c' for m in models_100['model']]
x = np.arange(len(models_100))

axes[0].bar(x, models_100['model_size_mb'], color=colors, alpha=0.85)
axes[0].set_xticks(x); axes[0].set_xticklabels(labels, fontsize=7)
axes[0].set_ylabel('Model Size (MB)'); axes[0].set_title('Model Size (100% data)', fontweight='bold')
axes[0].grid(True, alpha=0.3, axis='y')

axes[1].bar(x, models_100['inference_time_ms'], color=colors, alpha=0.85)
axes[1].set_xticks(x); axes[1].set_xticklabels(labels, fontsize=7)
axes[1].set_ylabel('Inference Time (ms)'); axes[1].set_title('Inference Time (100% data)', fontweight='bold')
axes[1].grid(True, alpha=0.3, axis='y')

plt.tight_layout()
plt.savefig(os.path.join(FIGURES_DIR, 'model_comparison.png'), dpi=150, bbox_inches='tight')
plt.close()

print("All 3 figures generated:")
for f in ['accuracy_vs_data.png', 'training_time.png', 'model_comparison.png']:
    print(f"  {FIGURES_DIR}/{f}")
