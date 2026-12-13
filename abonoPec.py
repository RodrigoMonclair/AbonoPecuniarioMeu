import pandas as pd
import sqlite3

df = pd.read_excel("dados/1479_Magistrados.xlsx", sheet_name="1479")
#print(df.dtypes)

conn = sqlite3.connect("dados/1479_Magistrados.db")
df.to_sql("f1479", conn, if_exists="replace", index=False)

# print(pd.read_sql(
#    """ SELECT Matricula, valorDec
#        FROM f1479
#         WHERE Matricula = ? AND CdRubrica = 101400
#         """, conn))


matricula = 313130
print("Matricula: ", matricula)

diasVendidos = 10     # 10 ou 30
diasJaPagos = 0        # dias lançados em meses anteriores

subsidio = pd.read_sql(
    """ SELECT valorDec
        FROM f1479
        WHERE Matricula = ? AND CdRubrica = 101400
        """, conn, params=(matricula,))
vlrSubsidio = subsidio["ValorDec"].iloc[0]
print("subsidio: ", vlrSubsidio)

substituicao = pd.read_sql(
    """ SELECT COALESCE(SUM(ValorDec), 0) AS valorDec
        FROM f1479
        WHERE Matricula = ? AND CdRubrica IN (101460, 115020, 115040, 115050) 
        """, conn, params=(matricula,))
vlrSubstituicao = substituicao["valorDec"].iloc[0]
print("Grat.Substituicao: ", vlrSubstituicao)

vpni = pd.read_sql(
    """ SELECT COALESCE(SUM(ValorDec), 0) AS valorDec
        FROM f1479
        WHERE Matricula = ? AND CdRubrica = 101410
        """, conn, params=(matricula,))
vlrVpni = vpni["valorDec"].iloc[0]
print("VPNI: ", vlrVpni)

ats = pd.read_sql(
    """ SELECT COALESCE(SUM(ValorDec), 0) AS valorDec
        FROM f1479
        WHERE Matricula = ? AND CdRubrica IN (102410, 102420, 202410, 204210)
        """, conn, params=(matricula,))
vlrAts = ats["valorDec"].iloc[0]
print("ATS: ", vlrAts)

total = round(vlrSubsidio + vlrAts + vlrSubstituicao + vlrVpni, 2)

baseLimitadaAoTeto = 46366.19 if total > 46366.19 else total
print ("Base limitada ao teto const.: ", baseLimitadaAoTeto)

abonoPermanencia = pd.read_sql(
    """ SELECT COALESCE(SUM(ValorDec), 0) AS valorDec
        FROM f1479
        WHERE Matricula = ? AND CdRubrica = 115550
        """, conn, params=(matricula,))
vlrAbonoPermanencia = abonoPermanencia["valorDec"].iloc[0]
print("Abono de Permanencia: ", vlrAbonoPermanencia)

reflexoNat = round(total/12, 2)
print("Reflexo de Natalina: ", reflexoNat)

baseAbono = total + vlrAbonoPermanencia + reflexoNat

abonoPecuniario = baseAbono / 30 * diasVendidos
tercoAbono = abonoPecuniario / 3
totalAbonoPecuniario = round(abonoPecuniario + tercoAbono, 2)

valorDia = totalAbonoPecuniario / diasVendidos
limite_30 = round((vlrSubsidio + vlrSubstituicao) * 0.3, 2)

diasRestantes = diasVendidos - diasJaPagos
diasLancar = 0
valorLancar = 0

for dia in range(1, diasRestantes + 1):
    proximoValor = dia * valorDia
    if proximoValor > limite_30:
        break
    diasLancar = dia
    valorLancar = proximoValor

saldoEmDias = diasVendidos - diasLancar
saldoEmValor = valorDia * saldoEmDias 

print("Abono Pecuniario: ", abonoPecuniario)
print("Ab. Pecuniario 1/3: ", tercoAbono)
print("Total de Abono Pecuniario: ",totalAbonoPecuniario)
print("limite de 30%: ", limite_30)
print("Quantidade de dias lançados: ", diasLancar)
print("Saldo em dias: ", saldoEmDias)
print("Saldo em R$: ", saldoEmValor)

