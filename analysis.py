# %% Влияние цен на нефть на курс рубля
# Укреплялся ли рубль в те месяцы, когда дорожала нефть Brent?
# Рост USD/RUB означает, что доллар стоит больше рублей, то есть рубль слабеет.
# Если при росте нефти рубль обычно укрепляется, ожидаем отрицательную корреляцию.
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

df = pd.read_csv('monthly.csv', parse_dates=['month'], index_col='month')
assert df.index.equals(pd.date_range('2015-12-01', '2025-12-01', freq='MS'))
assert (df > 0).all().all()
print(df.head(3))
print(df.tail(3))

# %% 1. Как менялись цены и курс
# Сначала посмотрим на два ряда по отдельности. Декабрь 2015 года нужен только для расчёта первого изменения.
colors = ['#00776E', '#B64823']
plt.rcParams.update({'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.spines.left': False, 'font.size': 11, 'text.color':'#192F47'})
def save_chart(name):
    plt.savefig('' + name + '.png', dpi=160, bbox_inches='tight')
    plt.show()
    plt.close()

fig, axes = plt.subplots(2, 1, figsize=(10, 5), sharex=True, layout='constrained')
for ax, col, title, color in zip(axes, df, ['Brent, долларов за баррель', 'Курс, рублей за доллар'], colors):
    s = df.loc['2016':, col]
    ax.plot(s.index, s, color=color, lw=2)
    ax.axvline(pd.Timestamp('2022-01-01'), ls='--', color='#8793A0')
    ax.set_title(title, loc='left', weight='bold')
    ax.grid(axis='y', alpha=.25)
    ax.margins(x=.01)
axes[1].set_xticks(pd.date_range('2016','2025',freq='YS'), range(2016,2026))
save_chart('levels')

# %% 2. Сравнение по месяцам
# Для каждого ряда делим среднее значение текущего месяца на среднее предыдущего, вычитаем единицу и умножаем на 100. Так оба изменения выражены в процентах.
d = df.pct_change(fill_method=None).dropna() * 100
d.to_csv('changes_pct.csv', float_format='%.6f')
early = d.loc[:'2021']
late = d.loc['2022':]

def describe_period(g):
    rising = g[g.brent > 0]
    return {'months': len(g), 'correlation': g.brent.corr(g.usd_rub),
            'oil_up': len(rising), 'oil_up_ruble_stronger': (rising.usd_rub < 0).sum(),
            'share_pct': 100 * (rising.usd_rub < 0).mean()}

periods = {'2016–2025': d, '2016–2021': early, '2022–2025': late}
stats = pd.DataFrame({k: describe_period(v) for k, v in periods.items()}).T
print(stats.round(3).to_string())
stats.to_csv('summary.csv', float_format='%.4f')

# %% 3. Почему важны отдельные месяцы
# Каждая точка обозначает месяц. Справа внизу находятся месяцы, когда нефть дорожала, а доллар дешевел. Прямая показывает линейную связь по всем точкам своего периода.
fig, axes = plt.subplots(1, 2, figsize=(10, 4.7), sharex=True, sharey=True, layout='constrained')
for ax, (label, g), color in zip(axes, list(periods.items())[1:], colors):
    x, y = g.brent, g.usd_rub
    ax.axhline(0, color='#ADB9C3', lw=1)
    ax.axvline(0, color='#ADB9C3', lw=1)
    ax.scatter(x, y, color=color, alpha=.72, s=32)
    slope, intercept = np.polyfit(x, y, 1)
    ends = np.array([x.min(), x.max()])
    ax.plot(ends, slope * ends + intercept, color=color, lw=2)
    ax.set_title(f'{label}    r = {x.corr(y):.2f}', weight='bold')
    ax.set_xlabel('Изменение Brent, %')
    ax.grid(alpha=.14)
axes[0].set_ylabel('Изменение USD/RUB, %')
for month, label in [('2022-03-01','Март 2022'), ('2022-04-01','Апрель 2022')]:
    axes[1].annotate(label, late.loc[month].values, xytext=(9,0), textcoords='offset points', va='center', fontsize=10)
save_chart('comparison')

# %% 4. Проверка устойчивости
# Уберём для проверки два месяца с наибольшим по модулю изменением курса во втором периоде. В основной выборке оставим все наблюдения. Дополнительно посчитаем корреляцию рангов, где важен порядок значений.
extreme = late.usd_rub.abs().nlargest(2).index
print(late.loc[extreme].round(2))
for label, g in [('2016–2021', early), ('2022–2025', late), ('Без двух месяцев', late.drop(extreme)), ('2023–2025', d.loc['2023':])]:
    print(f'{label}: Пирсон {g.brent.corr(g.usd_rub):.3f}, Спирмен {g.brent.rank().corr(g.usd_rub.rank()):.3f}')
