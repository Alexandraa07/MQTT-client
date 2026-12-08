# Documentație Client MQTT v5.0

## 1. Descrierea protocolului/mecanismului, scopul și cerințele funcționale

\- **Protocolul MQTT (Message Queuing Telemetry Transport)** este un protocol de mesagerie care permite aplicațiilor să schimbe mesaje prin intermediul unui server special, numit **broker**. MQTT folosește un model de comunicare numit _publish/subscribe_, prescurtat deseori _pub/sub_. În loc să trimită un mesaj direct către un anumit client, o aplicație îl publică pe un canal logic numit _topic_. Celelalte aplicații interesate se pot abona la topicul respectiv pentru a primi automat mesajele publicate.

Proiectul urmărește dezvoltarea unui client de rețea care implementează protocolul de comunicație **MQTT v5.0**, fără utilizarea unor biblioteci externe care oferă deja implementarea acestui protocol. Comunicarea cu brokerul MQTT va fi realizată prin intermediul unei conexiuni TCP, folosind socket-uri și stiva TCP/IP standard a sistemului de operare.

\- **Scopul** proiectului este dezvoltarea unui client de rețea care implementează protocolul MQTT v5.0 de la zero, utilizând socket-uri TCP pentru comunicare, fără a apela la biblioteci specializate care implementează deja protocolul.

\- **Cerințe funcționale**

### **CF1. Configurarea conexiunii la broker**

Aplicația trebuie să permită configurarea adresei brokerului MQTT la care clientul urmează să se conecteze.

### **CF2. Configurarea identificatorului clientului**

Aplicația trebuie să permită configurarea identificatorului unic al clientului (_Client ID_), utilizat la stabilirea conexiunii cu brokerul MQTT.

### **CF3. Configurarea mesajului Last Will**

Aplicația trebuie să permită configurarea mesajului _Last Will_, care va fi transmis brokerului la conectare și publicat de acesta în condițiile prevăzute de protocol, dacă respectiva conexiune se încheie neașteptat.

### **CF4. Monitorizarea parametrilor sistemului**

Aplicația trebuie să monitorizeze periodic parametri ai sistemului de calcul, precum încărcarea procesorului, memoria utilizată și temperaturile disponibile.

### **CF5. Publicarea periodică a parametrilor monitorizați**

Aplicația trebuie să publice periodic valorile parametrilor monitorizați pe topic-uri MQTT dedicate.

### **CF6. Recepționarea și afișarea datelor de la alte instanțe**

Aplicația trebuie să permită recepționarea și afișarea parametrilor publicați de alte instanțe ale clientului, indiferent dacă acestea rulează pe aceeași mașină sau pe alte calculatoare, cu condiția să existe conectivitate la broker și abonare la topic-urile corespunzătoare.

### **CF7. Autentificarea clientului**

Aplicația trebuie să permită configurarea unui nume de utilizator și a unei parole pentru autentificarea la brokerul MQTT.

### **CF8. Implementarea mecanismului Keep Alive**

Clientul trebuie să implementeze mecanismul _Keep Alive_ al protocolului MQTT v5, pentru gestionarea activității conexiunii și detectarea situațiilor în care aceasta nu mai este menținută corespunzător.

### **CF9. Implementarea nivelului QoS 0**

Clientul trebuie să implementeze nivelul QoS 0 (_at most once_), care permite transmiterea mesajelor fără confirmare la nivel MQTT.

### **CF10. Implementarea nivelului QoS 1**

Clientul trebuie să implementeze nivelul QoS 1 (_at least once_), care utilizează confirmarea livrării mesajului și poate permite retransmiterea acestuia.

### **CF11. Implementarea nivelului QoS 2**

Clientul trebuie să implementeze nivelul QoS 2 (_exactly once_), care utilizează schimbul de pachete de control prevăzut de protocol pentru a asigura livrarea mesajului o singură dată la nivelul protocolului MQTT.

### **CF12. Interfața grafică**

Aplicația trebuie să ofere o interfață grafică prin intermediul căreia utilizatorul să poată demonstra funcționalitățile implementate, în special configurarea adresei brokerului, a identificatorului clientului și a mesajului _Last Will_, precum și vizualizarea parametrilor monitorizați și recepționați.

### **CF13. Comunicarea prin socket-uri**

Clientul trebuie să utilizeze modulul socket pentru comunicarea prin rețea. Nu trebuie utilizate alte module, direct sau indirect, pentru lucrul cu stiva de comunicație. Mecanismele protocolului MQTT v5 trebuie implementate în cadrul proiectului, fără utilizarea unei biblioteci MQTT gata făcute.

##

## 2. Specificații tehnice

**Formatele mesajelor MQTT**

1. _Structura generală a unui pachet_

Protocolul MQTT utilizează pachete de control pentru realizarea operațiilor de conectare, publicare, abonare, confirmare și deconectare. Fiecare pachet are o structură definită la nivel de octeți, care permite clientului și brokerului să interpreteze corect informațiile transmise prin conexiunea TCP.

Un pachet MQTT poate conține trei componente principale:

- **Fixed Header (antet fix)** – este prezent în toate pachetele de control MQTT. Primul octet conține tipul _pachetului de control_, identificat prin primii patru biți, și indicatorii specifici tipului de pachet, reprezentați de ultimii patru biți. Următorul câmp, _Remaining Length_, indică numărul total de octeți care urmează după acest câmp, incluzând antetul variabil și payload-ul, dacă acestea există. Remaining Length este codificat ca un număr întreg cu lungime variabilă, folosind între unul și patru octeți.
- **Variable Header (antet variabil)** – conține informații suplimentare, în funcție de tipul pachetului. Structura și dimensiunea sa diferă de la un tip de pachet la altul.
- **Payload (conținut)** – conține datele efective ale mesajului sau informațiile necesare operației solicitate. Nu toate tipurile de pachete includ un payload. De exemplu, în proiectul nostru payload-ul pachetelor PUBLISH va putea conține parametrii monitorizați ai sistemului precum utilizarea procesorului, memoria utilizată și temperatura.

2. _Principalele tipuri de pachete_

b.1. **Pachetul CONNECT** este pachetul trimis de client pentru a iniția o conexiune MQTT. Acesta conține identificatorul clientului (_Client ID_), numele și versiunea protocolului, indicatorii de conectare, intervalul _Keep Alive_ și proprietățile de conectare. În funcție de configurare, pachetul poate conține și date de autentificare, precum numele de utilizator și parola, precum și informațiile necesare configurării mesajului _Last Will_.

Pachetul CONNACK este răspunsul brokerului la pachetul CONNECT. Acesta conține indicatorul de existență a sesiunii, un cod de motiv (_Reason Code_) și proprietăți specifice protocolului MQTT v5.0. Codul de motiv indică dacă solicitarea de conectare a fost acceptată sau respinsă.

b.2. **Pachetul PUBLISH** este utilizat pentru transmiterea unui mesaj către broker, asociat unui anumit topic. Acesta conține numele topicului, indicatorii specifici publicării, iar în cazul nivelurilor QoS 1 si 2, un identificator de pachet.

**Diferența principală:** CONNECT inițiază conexiunea cu brokerul, în timp ce PUBLISH transmite efectiv date prin acea conexiune.

3. _Organizarea topicurilor_

În MQTT, un **topic** este un șir de caractere utilizat pentru identificarea mesajelor și direcționarea acestora către clienții abonați.Topicurile sunt organizate ierarhic, nivelurile fiind separate prin caracterul /. Un topic nu trebuie creat în prealabil pe broker. În mod obișnuit, clientul poate publica un mesaj folosind un nume de topic valid sau se poate abona la un filtru de topic, fără să fie necesară inițializarea explicită a topicului. Organizarea topicurilor facilitează schimbul de informații dintre instanțele aplicației, fără ca acestea să fie nevoite să comunice direct între ele.

**Fluxuri de comunicare**

Comunicarea în cadrul aplicației se realizează prin protocolul MQTT v5.0, utilizând modelul publish/subscribe. Clientul comunică prin intermediul unui broker, care primește mesajele publicate și le transmite abonaților. Schimbul de date se desfășoară printr-o conexiune TCP, gestionată în Pyhton cu ajutorul modului socket.

1. Conectarea la broker

Procesul de comunicare începe atunci când utilizatorul se conectează la adresa IP sau hostname-ul brokerului. Odată stabilită conexiunea TCP, clientul trimite un pachet CONNECT care conține informații esențiale (clientID, Clean Start( indică dacă sesiunea anterioară a clientului trebuie reluată sau dacă se începe o sesiune nouă), keepAlive și date opționale precum nume de utilizator, parolă). Brokerul validează datele și răspunde cu un pachet CONNACK care conține un cod de stare ce confirmă dacă s-a acceptat sau s-a respins conexiunea.

2. Abonarea la topicuri

Clientul selectează sau configurează filtrul de topic dorit. Acesta construiește pachetul SUBSCRIBE și-l transmite brokerului. Înapoi primește pachetul SUBACK, care indică rezultatul abonării pentru fiecare filtru solicitat.Dacă abonarea este acceptată, brokerul poate transmite clientului mesajele care corespund filtrului respectiv.

3. Publicarea parametrilor monitorizați

Sunt colectate valorile disponibile ale parametrilor sistemului, aplicația asociind fiecărui parametru câte un topic corespunător. Pentru acest proiect s-a ales tipul JSON pentru convertirea valorilor ( pentru a putea fi afișate mai multe simultan). Clientul construiește pachetul PUBLISH și-l trimite brokerului prin conexiunea TCP existentă. Brokerul procesează mesajul și îl distribuie clienților care au abonamente compatibile, în conformitate cu regulile MQTT și nivelul QoS.

Comportamentul confirmărilor depinde de nivelul QoS:

**QoS 0:** Mesajul este transmis fără confirmare la nivel MQTT și fără un mecanism MQTT de retransmitere. Acest nivel este potrivit pentru date trimise frecvent, atunci când pierderea ocazională a unei valori este acceptabilă.

**QoS 1:** Mesajul este transmis până când expeditorul primește confirmarea PUBACK. Dacă nu primește confirmarea, poate retransmite mesajul. Așadar, destinatarul poate primi duplicate.

**QoS 2:** Acest nivel utilizează schimbul de pachete PUBLISH, PUBREC, PUBREL și PUBCOMP pentru a asigura livrarea mesajului exact o dată în cadrul mecanismului MQTT QoS 2. Procedura necesită mai multe schimburi de pachete decât QoS 0 și QoS 1.

4. Recepționarea mesajelor

Aplicația folosește un fir de execuție dedicat (Thread-ul de rețea), care verifică continuu socket-ul TCP și preia automat toate pachetele trimise de Broker, pentru a nu bloca interfața grafică în timp ce se așteaptă date de pe rețea.

**Stări**

Ciclul de viață al aplicației și respectarea mecanismelor MQTT sunt controlate prin intermediul unei mașini cu stări finite, care utilizează temporizatoare pentru controlul fluxului de date și al conexiunii TCP.

Aplicația gestionează fluxul de comunicație și ciclul de viață al conexiunii prin 3 stări principale:

1. _Non-existing State_

Aceasta reprezintă starea inițială în care nu există date salvate despre client pe broker. În această stare se revine și după expirarea intervalului de valabilitate a sesiunii.

2. _Connected State_

Reprezintă starea în care conexiunea de rețea este activă (clientul a trimis cererea de conectare CONNECT, iar brokerul a furnizat un răspuns de confirmare). Tot în această stare au loc schimbul de mesaje (PUBLISH) si gestionarea canalelor de comunicare (SUBSCRIBE/UNSUBSCRIBE).

3. _Disconnected State_

Apare atunci când conexiunea fizică se întrerupe, atunci când parametrul de expirare a sesiunii are o valoare diferită de zero. Pe parcursul acestui interval brokerul menține starea sesiunii (abonamentele active și mesajele neconfirmate cu nivelurile QoS1 și QoS2) până la reconectarea clientului sau la depășirea timpului stabilit.

**Temporizări**

MQTT folosește temporizările pentru a menține conexiunile vii, pentru a elibera resursele și pentru a preveni blocajele. Cele principale sunt:

1. **Keep Alive**

Este un interval exprimat în secunde care reprezintă timpul maxim permis care poate trece fără ca brokerul să primească un pachet de la client. Dacă clientul nu transmite date (PUBLISH), el este obligat să trimită periodic un pachet PINGREQ pentru a confirma că este activ. Brokerul confirmă recepția prin PINGRESP. În cazul în care brokerul nu detectează niciun pachet timp de 1.5 x Keep Alive, acesta consideră conexiunea pierdută și închide socket-ul.

2. **Session Expiry Interval**

Timp care determină cât păstrează brokerul starea sesiunii după ce conexiunea de rețea s-a întrerupt. Dacă are valoarea 0 înseamnă ca sesiunea se închide din momentul în care conexiunea s-a întrerupt. Dacă este setat la o valoare mai mare decât 0: temporizatorul începe să scadă în momentul deconectării. Dacă clientul se reconectează înainte de 0, sesiunea este reluată altfel, datele sunt șterse definitiv. Dacă este setat la valoarea 0xFFFFFFFF sesiunea nu expiră niciodată cât timp brokerul rulează.

3. **Message Expiry Interval**

Definește durata de viață, în secunde a unui mesaj. Dacă un mesaj stă în coada brokerului așteptând ca un client offline să se reconecteze și temporizatorul expiră brokerul șterge mesajul și nu îl mai livrează.

4. **Server Keep Alive**

Opțiune prin care brokerul poate impune un timp de Keep Alive pentru a împiedica clienții să seteze timpi exagerați.

**Pachete utilizate:**

1. CONNECT - Inițialiează conexiunea dintre client și broker
2. CONNACK - Reprezintă răspunsul brokerului la CONNECT și indică dacă solicitarea de conectare a fost acceptată
3. PUBLISH - Trimite un mesaj către broker sau transportă un mesaj primit de la broker
4. PUBACK - Confirmă primirea unui mesaj PUBLISH cu QoS 1
5. PUBREC - Confirmă primirea unui mesaj PUBLISH cu QoS 2 și începe etapa de confirmare în două faze
6. PUBREL - Continuă schimbul QoS 2 după ce expeditorul primește PUBREC
7. PUBCOMP - Confirmă încheierea schimbului QoS 2
8. SUBSCRIBE - Cere brokerului să trimită clientului mesajele publicate pe anumite topicuri
9. SUBACK - Răspunde la o solicitare SUBSCRIBE și indică rezultatul fiecărui abonament
10. UNSUBSCRIBE - Solicită eliminarea unuia sau mai multor abonamente
11. UNSUBACK - Confirmă primirea și procesarea cererii UNSUBSCRIBE
12. PINGREQ - Verifică dacă brokerul este încă disponibil și menține activă conexiunea atunci când nu există alt trafic
13. PINGRESP - Este răspunsul brokerului la PINGREQ și confirmă că acesta a răspuns la verificarea de conectivitate
14. DISCONNECT - Încheie controlat conexiunea MQTT

##

## 3. Împărțirea activităților

**Asultanei Alexandra:**

1. Comunicare TCP cu brokerul folosind socket.
2. Implementarea pachetelor MQTT v5.0.
3. Conectare și publicare mesaje (CONNECT, PUBLISH).
4. Implementarea QoS 0 și QoS 1.
5. Monitorizare CPU și RAM.
6. Publicarea periodică a datelor și Keep Alive.

**Ursachi Maria:**

1. Realizarea interfeței grafice.
2. Configurarea brokerului și autentificării.
3. Abonare și recepționare mesaje (SUBSCRIBE, SUBACK).
4. Implementarea QoS 2.
5. Monitorizarea temperaturilor.
6. Configurarea Last Will și afișarea datelor primite.

**Activități comune:**

- Integrarea interfeței cu clientul MQTT.
- Testarea comunicării între două instanțe.
- Verificarea autentificării, QoS, Keep Alive și Last Will.
- Finalizarea documentației.

Bibliografie:

<https://www.hivemq.com/mqtt/mqtt-5/>

<https://www.cedalo.com/blog/mqtt-connection-beginners-guide>

<https://aws.amazon.com/what-is/mqtt/>
