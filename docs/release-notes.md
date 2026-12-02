# Rapport gepland versus werkelijk: wat er veranderd is

**Wat er mis was.** Vanaf de week van 4 mei toonde het rapport nul geproduceerde stuks, terwijl de productie normaal liep.

**De oorzaak.** Na een update op 4 mei schrijft het systeem op de werkvloer de ordernummers met extra nullen vooraan. Het rapport herkende ze daardoor niet meer als dezelfde orders als in het ERP, en telde die productie niet mee.

**Wat er nu klopt.** De ordernummers uit beide systemen worden op dezelfde manier gelezen. De weken vanaf 4 mei tonen weer de werkelijke productie; de cijfers van april veranderen niet. Ook drie planningsorders waarvan de productcode een spatie bevatte, worden nu herkend.

**Wat je moet doen.** Niets. De cijfers van mei zijn hersteld, en een automatische test bewaakt voortaan dat de ordernummers op beide plaatsen hetzelfde gelezen worden.
