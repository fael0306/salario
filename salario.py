import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

arquivo = r"C:\Users\rafael.balbino\Downloads\salario-main\salario-main\salarionominalnecessario.csv"
salarios = pd.read_csv(arquivo, sep=",", encoding="latin_1")

# Garantir que colunas estejam limpas (evita espaços invisíveis)
salarios.columns = salarios.columns.str.strip()

# Converter 'Período' (ex.: Dec-25) -> datetime
salarios["Período"] = salarios["Período"].astype(str).str.strip()
salarios["Período_dt"] = pd.to_datetime(salarios["Período"], format="%b-%y", errors="coerce")

# Converter numéricos (por segurança)
cols_num = ["Salário mínimo nominal", "Salário mínimo necessário"]
salarios[cols_num] = salarios[cols_num].apply(pd.to_numeric, errors="coerce")

# Calcula percentual
salarios["perc"] = salarios["Salário mínimo nominal"] / salarios["Salário mínimo necessário"]

# Limpa e ordena
salarios = salarios.dropna(subset=["Período_dt", "perc"]).sort_values("Período_dt")

# Filtra desde 2019-01
salarios_2019 = salarios[salarios["Período_dt"] >= "2019-01-01"]

print("Período plotado:", salarios_2019["Período_dt"].min(), "→", salarios_2019["Período_dt"].max())
print("Linhas no recorte:", len(salarios_2019))

# Plot
plt.figure(figsize=(12, 5))
plt.plot(salarios_2019["Período_dt"], salarios_2019["perc"], linewidth=2)

plt.xlabel("Período")
plt.ylabel("Percentual do necessário possuído pelo mínimo")
plt.title("Salário mínimo nominal / necessário (desde 2019)")
plt.grid(True, alpha=0.3)

ax = plt.gca()
ax.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
ax.xaxis.set_major_formatter(mdates.DateFormatter("%m/%Y"))
plt.xticks(rotation=45)

# ✅ Linha vertical separando as fases (Jan/2023)
corte = pd.Timestamp("2023-01-01")
ax.axvline(corte, color="red", linestyle="--", linewidth=2, alpha=0.8)
ax.text(corte, ax.get_ylim()[1], "Jan/2023", color="red",
        rotation=90, va="top", ha="right", fontsize=9)

plt.tight_layout()
plt.show()