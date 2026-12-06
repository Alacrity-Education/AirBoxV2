# Minută – 5 noiembrie 2026

**Participanți:** Ilinca, Iustin, Alex, Delia, Luca, Tudor

## I. Pitch FCB

**Mesaje cheie:** Putem menționa că partea tehnică a fost finanțată prin FCB, iar cazarea și bootcamp-ul au fost finanțate de universitatea din SUA.

Ce trebuie pregătit pentru pitch:
- un Airbox fizic;
- un render 3D al Airbox-ului (obiectul sa poata fi rotit live) - 16+ poze din unghiuri ca webpage / gif / mp4;
- un redesign al interfeței Grafana (sau o interfață nouă), mai simplă, mai interactivă și mai clară, ușor de înțeles de juriu chiar și de la distanță (TODO: Luca & Alex Vineri).

## II. Airbox V3 ABE (versiunea educațională pentru școli)

**Ce am învățat din V2:** Din punct de vedere funcțional, V2 a mers foarte bine, cu excepția unor componente chinezești defecte. Vizual însă nu este atractiv. O soluție ar fi o matrice 9x9 de LED-uri RGB care să afișeze o față zâmbitoare sau tristă, simboluri ori date. Furnizeaza lumina ambientala. 

**Cerințe pentru V3:**
- trebuie să fie obligatoriu un material educațional;
- să arate bine și să fie interactiv (how?);
- să fie destinat exclusiv utilizării în interior;
- să fie alimentat permanent de la priză, cu baterie (minim 10-15 minute pentru a putea fi mutat la o alta sursa de curent - 2S LiIon), fără panou solar;
- să suporte actualizări software OTA (over-the-air);
- să aibă un cod QR care duce la pagina publica cu datele măsurate.
- Config de cost ABI3

**Model de vânzare:** Se vinde ca kit educațional, deci fără garanție. Va fi construit de elevi și profesori.

**Cost estimat:** 140$, include cartela SIM (11$ per dispozitiv pentru 2 ani).

**Măsurători:** CO2, PM (senzor Sensirion SEN66 sau alte variante). Rămâne de stabilit ce alte măsurători sunt relevante pentru școli.

**Asamblarea în școli:**
- placa cu componente vine deja lipită; elevii doar conectează conectorii și asamblează carcasa - LEGO;
- Daca asamblarea se face la bootcamp la laboratorul Alacrity, studentii pot sa lipeasca ei piesele

**De clarificat:**
- Înainte de a începe proiectarea electronicii și a carcasei, avem nevoie de cerințe minime de dimensiuni și de constrângerile de design. (ToDo: Iustin sa dea requirement-uri inițiale de dimensiuni, Delia o sa propuna idei de design interactiv)
- Ar trebui montat lângă/pe aparatul de aer condiționat, ca să fie ferit de elevi. Alimentat din aceeasi priza. 

## III. Airbox modular pentru Kickstarter

O variantă în stil educațional, construită din module, pe care oamenii să o poată asambla ușor acasă. Identic cu Educational, doar ca interiorul segmentat pe module reutilizabile in proiecte. 

Cost estimat +15%.

## IV. Airbox pentru clienți B2B

**Principii generale:**
- fără accent pe design estetic;
- funcționale și de tip plug-and-play.

1. Varianta indoor (ABXI)
    - Măsoară CO2, PM, VOC și formaldehidă.
    - Senzorul de VOC costă aproximativ 40 $ (informație de la Iustin).

2. Varianta outdoor (ABXO)
    - Măsoară VOC, O3, NO2 și PM (exemplu de senzor: Sensirion SEN63).
    - Senzorii sunt conectați prin cablu.
    - Constrângeri: temperatura de operare (atât pentru senzori, cât și pentru baterie; pentru baterie există soluții) și condensul.

## IV. Conformitate EAQI și platforma de date

Ne trebuie: 
* EN 14211
* EN 12341
* EN 14625

O variantă de Airbox care să respecte cerințele EAQI nu este realistă pe termen scurt, din cauza numeroaselor constrângeri, în special financiare si obstacole legale. Mai multe detalii despre requirement-urile EAQI se gasesc pe pagina https://wiki.alacrity.ro/en/Projects/EAQI/EAQIRequirements.

**Propunere:** Să intrăm inițial pe platformă doar cu metrica PM si cu celelalte metrici (non-compliant eAQI) doar in platforma noastra. 

Putem da rating-ul EPA AQI (Americani) pe propria platforma pentru ca nu este nevoie sa ne certifice nimeni.  

## Note

**Resurse:** Mai multe detalii legate de cost se gasesc pe pagina https://wiki.alacrity.ro/en/Projects/AirBoxV3.