import streamlit as st

# Заголовок приложения
st.title("📊 Sword Damage Calculator per Hit")

st.write("📗 Note if you have used crit relic, which adds up to 150% CSD and a sword up to 100% CSD, add these values in the CSD field")

# Параметры от пользователя (с игровыми терминами)
base_damage = st.number_input("Damage", min_value=1.0, value=375.0, step=1.0)

heavy_hit_chance_percent = st.number_input("Heavy Hit Chance (%)", 0, 100, 1)
heavy_hit_chance = heavy_hit_chance_percent / 100.0

crit_chance_percent = st.number_input("CSC (%)", 0, 100, 15)
crit_chance = crit_chance_percent / 100.0

crit_multiplier_percent = st.number_input("CSD (%)", min_value=150, value=200, step=1)
crit_multiplier = crit_multiplier_percent / 100.0

# Рассчитываем вероятности всех комбинаций (независимые события)
p_normal = (1 - crit_chance) * (1 - heavy_hit_chance)  # no crit, no heavy
p_crit_only = crit_chance * (1 - heavy_hit_chance)     # crit, no heavy
p_heavy_only = (1 - crit_chance) * heavy_hit_chance     # heavy, no crit
p_both = crit_chance * heavy_hit_chance                 # crit + heavy (x2 * multiplier)

# Средний урон (матожидание)
mean_damage = (
    base_damage * p_normal +
    base_damage * crit_multiplier * p_crit_only +
    base_damage * 2 * p_heavy_only +
    base_damage * 2 * crit_multiplier * p_both
)

# Минимальный и максимальный урон
min_damage = base_damage
max_damage = base_damage * 2 * crit_multiplier  # x2 от heavy + crit multiplier

# Вывод статистики
st.subheader("📊 Damage Statistics")
col1, col2, col3 = st.columns(3)
col1.metric("Min Damage", f"{min_damage:.0f}")
col2.metric("Avg Damage", f"{mean_damage:.0f}")
col3.metric("Max Damage", f"{max_damage:.0f}")