import streamlit as st
from collections import Counter
import matplotlib.pyplot as plt
import pandas

# 🗡️ Sword Damage Calculator per Hit
st.set_page_config(page_title="Sword Damage Calculator", layout="wide")
st.title("📊 Sword Damage Calculator per Hit")

# --- Player Stats ---
st.header("Player Stats")
st.markdown(
    "Note: If you have used a relics open sidebar and choose your relics for affect."
)

# Base inputs
def get_percentage_input(label, default):
    val = st.number_input(label, min_value=0.0, max_value=100.0, value=float(default), step=1.0)
    return val / 100.0

base_damage = st.number_input("Base Damage", min_value=1.0, value=375.0, step=1.0)
heavy_chance = get_percentage_input("Heavy Hit Chance (%)", 0)
crit_chance = get_percentage_input("Crit Chance (%)", 15)
crit_multiplier = st.number_input(
    "Crit Damage Multiplier (%)", min_value=100.0, value=200.0, step=1.0
) / 100.0

# Compute probabilities
def compute_probs(crit, heavy):
    p_normal = (1 - crit) * (1 - heavy)
    p_crit = crit * (1 - heavy)
    p_heavy = (1 - crit) * heavy
    p_both = crit * heavy
    return p_normal, p_crit, p_heavy, p_both

# --- Relic Stats ---
st.header("Relic Stats")

# Define relic progression using helper

def build_progression(step_values, step_name):
    progression = [Counter()]
    for val in step_values:
        progression.append(progression[-1] + Counter({step_name: val}))
    return progression

def build_progression(step_values, step_name):
    """
    Build a progression of Counters.
    step_name: either a string key or a callable that returns a dict for a given value.
    """
    progression = [Counter()]
    for val in step_values:
        if callable(step_name):
            bonus = step_name(val)
            progression.append(progression[-1] + Counter(bonus))
        else:
            progression.append(progression[-1] + Counter({step_name: val}))
    return progression

# Sword relic: adds to CSC or CSD
sword_csc = [20]
sword_csd = [50]
# Build: base, +CSC, +CSC+ CSD
sword_relics = [Counter()]
sword_relics.append(sword_relics[-1] + Counter(CSC=sword_csc[0]))
sword_relics.append(sword_relics[-1] + Counter(CSD=sword_csd[0]))

sword_labels = [
    "Base Sword",
    f"Sword +{sword_csc[0]}% Crit Chance",
    f"Sword +{sword_csc[0]}% CSC, +{sword_csd[0]}% CSD",
]

# Melee mastery relic: +20 each level
melee_relics = build_progression([20, 20, 20, 20], "Damage")
melee_labels = [
    "Base Melee Mastery",
    "+20 Damage",
    "+40 Damage",
    "+60 Damage",
    "+80 Damage",
]

# Heavy Hitter relic: +5% heavy hit chance per level
hh_relics = build_progression([5]*8, "HH")
hh_labels = [f"Level {i} (+{5*i}% Heavy Chance)" for i in range(len(hh_relics))]

# Precision relic: mix of CSC and CSD bonuses
precision_bonuses = [10, 10, 10, 10, 75, 10, 10, 75]
precision_relics = build_progression(precision_bonuses, lambda v: {'CSC': v} if v<75 else {'CSD': v})
# Build labels dynamically
precision_labels = []
CSC = 0
CSD = 0
for i, bonus in enumerate([0] + precision_bonuses):
    if bonus == 10:
        CSC += bonus
    else:
        CSD += bonus

    if bonus == 0:
        precision_labels.append("Base Precision")
    elif CSD == 0:
        precision_labels.append(f"+{CSC}% Crit Chance")
    else:
        precision_labels.append(f"+{CSD}% CSD +{CSC} CSC")

# Sidebar selections
st.subheader("⚔️ Sword Relic Level")
sel_sword = st.selectbox("Choose Sword Relic:", options=sword_labels)
st.subheader("💥 Melee Mastery")
sel_melee = st.selectbox("Choose Mastery Level:", options=melee_labels)
st.subheader("🏋️ Heavy Hitter")
sel_hh = st.selectbox("Choose Heavy Hitter Level:", options=hh_labels)
st.subheader("🎯 Precision")
sel_prec = st.selectbox("Choose Precision Level:", options=precision_labels)

# Map selections to Counters
current = Counter()
current += sword_relics[sword_labels.index(sel_sword)]
current += melee_relics[melee_labels.index(sel_melee)]
current += hh_relics[hh_labels.index(sel_hh)]
current += precision_relics[precision_labels.index(sel_prec)]

# Display bonuses
st.subheader("Final Modifiers from Relics")
if current:
    st.json(dict(current))
else:
    st.write("No active relic bonuses.")

max_crit_chance = min(1, crit_chance + 0.6)
max_heavy_chance = min(1, heavy_chance + 0.4)

crit_chance += current["CSC"] / 100
crit_multiplier += current["CSD"] / 100
heavy_chance += current["HH"] / 100
base_damage += base_damage * current["Damage"] // 100
heavy_chance = min(1, heavy_chance)
crit_chance = min(1, crit_chance)

p_normal, p_crit, p_heavy, p_both = compute_probs(max_crit_chance, max_heavy_chance)

max_mean_damage = (
    base_damage * p_normal
    + base_damage * crit_multiplier * p_crit
    + base_damage * 2 * p_heavy
    + base_damage * 2 * crit_multiplier * p_both
)

p_normal, p_crit, p_heavy, p_both = compute_probs(crit_chance, heavy_chance)

# Expected damage
mean_damage = (
    base_damage * p_normal
    + base_damage * crit_multiplier * p_crit
    + base_damage * 2 * p_heavy
    + base_damage * 2 * crit_multiplier * p_both
)

min_damage = base_damage * (
    2 if heavy_chance == 1 else 1
) * (
    crit_multiplier if crit_chance == 1 else 1
)
max_damage = base_damage * 2 * crit_multiplier

# Damage metrics
st.header("Damage Statistics")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Min Damage", f"{min_damage:.0f}")
c2.metric("Avg Damage", f"{mean_damage:.0f}")
c3.metric("MaxAvg Damage", f"{max_mean_damage:.0f}")
c4.metric("Max Damage", f"{max_damage:.0f}")


cs = st.columns(4)
lst = [
    [p_normal, base_damage, "Base"],
    [p_crit, base_damage * crit_multiplier, "Crit"],
    [p_heavy, base_damage * 2, "Heavy Hit"],
    [p_both, base_damage * crit_multiplier * 2, "Both"]
]
lst.sort(key=lambda x: (x[1], x[0]))

df = pandas.DataFrame(lst, columns=["p", "d", "c"])
for i, (c, (k, v, cm)) in enumerate(zip(cs, lst)):
    c.metric(f"{cm} Chance", f"{k:.2%}")
    c.metric(f"{cm} Damage", f"{v:.0f}")

c1, c2 = st.columns(2)
with c1:
    plot_df = df[df["p"] > 0]
    plot_df.loc[:, "c"] = plot_df["c"] + " " + plot_df["d"].astype("str")
    clrs = ["cyan", "green", "orange", "red"][-len(plot_df):]
    fig1, ax1 = plt.subplots(figsize=(5, 5))
    ax1.pie(plot_df["p"], labels=plot_df["c"], autopct="%.1f%%", startangle=90, wedgeprops={
        'edgecolor': 'black',
        'linewidth': 1
    }, colors=clrs)
    ax1.set_title("Damage Contribution (Pie)")
    st.pyplot(fig1)

with c2:
    plot_df = df[df["p"] > 0]
    fig2, ax2 = plt.subplots(figsize=(5, 5))
    ax2.bar(plot_df["p"].cumsum() - plot_df["p"] / 2, plot_df["d"], width=plot_df["p"], edgecolor="black", color=clrs)
    ax2.set_xlim((0, 1))
    ax2.set_title("Damage Contribution (Histogram)")
    st.pyplot(fig2)