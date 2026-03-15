"""
I denne oppgaven ønsker jeg å undersøke hvordan ulike faktorindekser presterer i forhold til markedsindeksen (her også bare kalt indeks).
Faktorindeksene som jeg ønsker å titte nærmere på er kvalitet, verdi og momentum. 
Formålet er å finne ut om disse faktorindeksene har slått markedsindeksen over tid,
både absolutt avkastning og risikojustert avkastning. 
Alle indeksene jeg har benyttet meg av er MSCI indekser. 

1.	Først så skal jeg plotte alle indeksene inn i ett linjediagram. 

2.	Lager en funksjon for å beregne annualisert avkastning. 

3.	Lager en for-løkke for å sjekke hvordan de ulike faktorindeksene har gjort det mot markedsindeksen. 

4.	Bergene risikojustert avkastning. I denne delen lager jeg en funksjon hvor jeg tar utgangspunkt i Treynor ratio,
 men jeg har bare forenklet formelen og dermed har jeg kalt denne «raw Treynor ratio». 
 Raw Treynor ration er annualisert avkastning dividert på beta. 
 Beta er et mål på systematisk risiko i markedet. 
 Den sier altså noe om hvor mye risiko en indeks har i forhold til markedsindeksen. 

5.	Lager en ny for-løkke for å sjekke risikojustert avkastning i forhold til markedsindeks. 

6.	Lager en tabell med alle de viktige funnene i analysen. Annualisert avkastning, beta og Treynor ratio. 
Til slutt eksportert denne tabellen til en CSV fil. 

"""

#  Husk å installere nødvendige biblioteker i terminalen før du kjører koden! Empyrical var ikke noe jeg hadde fra før.


#### importere nødvendige biblioteker som er nødvendig for å løse oppgaven ####
import pandas as pd #  brukes for datahåndtering
import matplotlib.pyplot as plt #  brukes for å lage grafer
import empyrical as ep  #  brukes for finansiell analyse, beregninger av risko og avkastning


# Laste inn data fra en Excel-fil
file_path = r"C:\Users\Kristina\Documents\Python USN\Prosjektoppgave\Datagrunnlag.xlsx" #  henter filen fra den gitte filstien
df = pd.read_excel(file_path)


#### Data håndtering - lage nye kolonner for prosentvis endring (delta) og en rebased tidsserie for hver indeks  ####


# Oppretter en ny serie basert på prosentvis endring (delta) gitt underliggende data i Excelfil.
df['delta_indeks']= df['MSCI WORLD U$ - MSCI Net Return (NOK)'].pct_change()
df['delta_verdi'] = df['MSCI WORLD ENHANCED VALUE $ - MSCI Net Return (NOK)'].pct_change()
df['delta_momentum'] = df['MSCI WORLD MOMENTUM $ - MSCI Net Return (NOK)'].pct_change()
df['delta_kvalitet'] = df['MSCI WORLD QUALITY $ - MSCI Net Return (NOK)'].pct_change()

#  Rebase tidsseriene
#Verdi
df['delta_verdi'] = df['delta_verdi'].fillna(0) #  Erstatter første veriden med null pga ingen verdi (/edring) i første celle. 
df['r_verdi'] = 100 * (1 + df['delta_verdi']).cumprod()# Lag rebased tidsserie som starter på 100 
#Indeks
df['delta_indeks'] = df['delta_indeks'].fillna(0)
df['r_indeks'] = 100 * (1 + df['delta_indeks']).cumprod()
#Momentum
df['delta_momentum'] = df['delta_momentum'].fillna(0)
df['r_momentum'] = 100 * (1 + df['delta_momentum']).cumprod()
#Kvalitet
df['delta_kvalitet'] = df['delta_kvalitet'].fillna(0)
df['r_kvalitet'] = 100 * (1 + df['delta_kvalitet']).cumprod()


#### Linjediagram - Historisk utviking over de ulike indeksene  ######

plt.figure(1)
#  Alle indeksene  skal med i linjediagramet: 
plt.plot(df['Date'], df['r_verdi'], label='Verdi')
plt.plot(df['Date'], df['r_indeks'], label='Indeks', linestyle='--')    #  Ønsker en annen linjetype for markedsindeksen
plt.plot(df['Date'], df['r_momentum'], label='Momentum')
plt.plot(df['Date'], df['r_kvalitet'], label='Kvalitet')

plt.xlabel('Dato')
plt.ylabel('Utvikling')
plt.title('Historisk utvikling for de ulike faktoren og indeks')
plt.legend()
plt.savefig('Historisk_utvikling.png') 
plt.show() 


######   Beregne annualisert avkastning  ##########

#  Oppretter en funksjon for å beregne annualisert avkastning for indeksene 

def fun_annualisert(serie, dates):
    start_date = dates.iloc[0] #  startdato er den første datoen i den gitte tidsserien
    end_date = dates.iloc[-1] #  sluttdato er den siste datoen i den gitte tidsserien
    periode= (end_date - start_date).days / 365.25  #  beregner perioden i den gitte tidsserien 
    total_return = ((serie.iloc[-1] / serie.iloc[0]) - 1) #  beregner totalavkastning 
    annualisert_return = (((1 + total_return) ** (1 / periode)) - 1)*100 #  beregner annualisert avkastning 

    return annualisert_return

ann_verdi= fun_annualisert(df['r_verdi'], df['Date'])  #  beregner annualisert avkastning for verdi-indeksen
ann_indeks= fun_annualisert(df['r_indeks'], df['Date'])  #  beregner annualisert avkastning for markedsindeksen
ann_momentum= fun_annualisert(df['r_momentum'], df['Date'])  #  beregner annualisert avkastning for momentum-indeksen 
ann_kvalitet= fun_annualisert(df['r_kvalitet'], df['Date'])  # beregner annualisert avkastning for kvalitets-indeksen 

print("Annualisert avkastning for verdi:", f"{ann_verdi:.2f}%")
print("Annualisert avkastning for indeks:", f"{ann_indeks:.2f}%")
print("Annualisert avkastning for momentum:", f"{ann_momentum:.2f}%")
print("Annualisert avkastning for kvalitet:", f"{ann_kvalitet:.2f}%")


##### For-løkke for å sammenligne avkastningen for alle faktorene opp mot indeks ##### 

# Oppretter en dictionary for faktorindeksene og deres tilhørende annualisert avkastning
faktorer = {
    "verdi": ann_verdi,
    "kvalitet": ann_kvalitet,
    "momentum": ann_momentum
}

#Lager en for-løkke for å finne ut hvordan hver enkelt faktor har gjort det mot indeks 

for navn, avk in faktorer.items():
    if ann_indeks > avk:
        print(f"Indeks slår {navn} ({ann_indeks:.2f}% > {avk:.2f}%)")
    elif ann_indeks < avk:
        print(f"{navn.capitalize()} slår indeks ({avk:.2f}% > {ann_indeks:.2f}%)")
    else:
        print(f"Indeks og {navn} er like ({ann_indeks:.2f}%)")


#### Beregne risikojustert avkastning ####

#  Oppretter en funksjon for å kunne beregne "raw Treynor ratio". 
def fun_raw_Treynor_ratio(ann_serie, Beta):
    treynor_ratio = (ann_serie / Beta)/100
    return treynor_ratio

#  beregner beta 
beta_verdi = ep.beta(df['delta_verdi'], df['delta_indeks'])
beta_momentum = ep.beta(df['delta_momentum'], df['delta_indeks'])
beta_kvalitet = ep.beta(df['delta_kvalitet'], df['delta_indeks'])
beta_indeks=1 #  Markedsindeks har alltid beta lik 1 (siden den er referansen for seg selv)

raw_Treynor_verdi= fun_raw_Treynor_ratio(ann_verdi,beta_verdi)
raw_Treynor_momentum= fun_raw_Treynor_ratio(ann_momentum,beta_momentum)
raw_Treynor_kvalitet= fun_raw_Treynor_ratio(ann_kvalitet,beta_kvalitet)
raw_Treynor_indeks= fun_raw_Treynor_ratio(ann_indeks,beta_indeks)


raw_faktorer = {
    "verdi": raw_Treynor_verdi,
    "kvalitet": raw_Treynor_kvalitet,
    "momentum": raw_Treynor_momentum
}
#  Lager en for-løkke for å sjekke risikojustert avkastning mot markedsavkstning (indeks) for hver faktorindeks. 
for navn, raw in raw_faktorer.items():
    if raw_Treynor_indeks > raw:
        print(f" {navn} faktoren underpresterer markedet basert på risikojustert avkastning ({raw_Treynor_indeks:.2f} > {raw:.2f})")
    elif raw_Treynor_indeks < raw:
        print(f"{navn.capitalize()} faktoren har meravkastning relativt markedet basert på risikojustert avkastning({raw:.2f} > {raw_Treynor_indeks:.2f})")
    else:
        print(f"Indeks og {navn} er like ({raw_Treynor_indeks:.2f}) basert på risikojustert avkastning")


 #### Lager en oversiktig tabell med oppsummering  av noen av de viktigste bergningene over som eksporteres over til en CSV-fil ####

#  lager en tabell 
risiko_og_avkastning_tabell = pd.DataFrame(
    {
        "Faktor":   ["Verdi", "Momentum", "Kvalitet", "Indeks"],
        "Årlig avkastning": [ann_verdi, ann_momentum, ann_kvalitet, ann_indeks],
        "Beta":     [beta_verdi, beta_momentum, beta_kvalitet, beta_indeks],
        "Raw Treynor ratio": [
            raw_Treynor_verdi,
            raw_Treynor_momentum,
            raw_Treynor_kvalitet,
            raw_Treynor_indeks,
        ],
    }
)

#  Printer ut for å sjekke hvordan dette skrives ut i tabell 
print(risiko_og_avkastning_tabell.to_string(index=False, formatters={
    "Årlig avkastning": "{:.2f}".format,
    "Beta": "{:.2f}".format,
    "Raw Treynor ratio": "{:.2f}".format
}))

#  Eksportere tabell til CSV. Lagres i samme mappe som filen er i. 
risiko_og_avkastning_tabell.to_csv(
    r"C:\Users\Kristina\Documents\Python USN\Prosjektoppgave\\resultat_tabell.csv",
    index=False, #  Fjerner indekskolonnen til dataframe'n i CSV-filen
    encoding="utf-8"
)



