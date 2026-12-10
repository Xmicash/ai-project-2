# Werkdocument voor het verslag

Zet de link naar de repository met de definitieve Project 2-code bovenaan. Maximaal vier inhoudelijke pagina’s, plus eventueel één pagina LLM-verklaring.

## 1. Aanpassingen aan Project 1
Gebruik de README en dispatch.py om de route van melding tot teamtoewijzing te beschrijven. Loop één voorbeeld zelf na: wanneer is iedere hulpverlener vrij en in dienst, wanneer arriveert de laatste benodigde skill en vanaf wanneer kan het team opnieuw vertrekken? Leg de overstap van gezamenlijke backtracking naar sequentiële toewijzing uit.

## 2. Q-learning en evaluatie
Beschrijf toestand, acties, beloning en de verbinding met de allocator. Reken één update uit en leg uit waarom de laatste stap van de dag anders is. Leg uit welke gegevens bij beslissingen beschikbaar zijn en hoe training, validatie en evaluatie gescheiden blijven.

Open resultaten in results/validation.csv en results/evaluation.csv. Controleer zelf de gekozen checkpointscore, tel de geholpen incidenten en vergelijk per dag. Vergelijk ook met always_conserve. Kijk bijvoorbeeld naar dag 1 en dag 4: welke prioriteiten verklaren het verschil? Benoem wat de cijfers laten zien en welk mechanisme nog een hypothese is. Schrijf zelf welke controles jullie uitvoerden, wat jullie zagen en welke beperkingen jullie vaststelden.

## 3. Verbetering en gewijzigde eis
Mogelijke mondelinge oefening: stel dat iedereen vóór het einde van zijn shift terug op de basis moet zijn. Welke basislocatie, terugreis en eindtijd moet de allocator dan kennen? Wat betekent dit voor teamselectie, routing en beschikbaarheid? Werk één concreet grensgeval en een test uit. Dit is een voorstel.

## LLM-verklaring voor eigen controle
In deze chatsessie hielp ChatGPT/Codex (GPT-6) met de opdrachtinterpretatie, uitwerking van code, tests, experimenten en documentatie. Eerste inhoudelijke prompt in deze sessie: “wat moet ik hier doen leg de assignment uit”. Controleer of jullie eerder elders al een inhoudelijke prompt gebruikten en vermeld ook andere modellen, gebruik voor taalcorrectie en hoe jullie zelf code, uitleg en cijfers hebben gecontroleerd.
