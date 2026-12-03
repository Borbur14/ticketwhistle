# Finals and big games (Borja, 3 Dec 2026: "go ahead with the UCL final, make it the default for all big games and tournaments").
# Same model as the national-team tournaments in nations.py: one page per final in 8 languages, followable like a club
# (its id goes in the signup "club" field), and a sale with a date becomes a window in /api/v1/windows.json.
# Every fact below was read on the organiser's own pages on 3 Dec 2026 (source of each final in "src"):
#   UCL final  — uefa.com: Estadio Metropolitano, Madrid, Saturday 5 June 2027
#   UEL final  — uefa.com: Stadion Frankfurt, Wednesday 26 May 2027; semi-finals 29 April & 6 May 2027
#   UECL final — uefa.com: Beşiktaş Stadium, Istanbul, Wednesday 2 June 2027; semi-finals 29 April & 6 May 2027
#   Supercopa  — rfef.es (17 Sep 2026): Istanbul, semis 2 & 3 Feb, final 6 Feb 2027, 20:00 Spanish time; tickets on sale from 1 Nov 2026 on tickets.rfef.es
#   Copa final — rfef.es: La Cartuja (Seville) hosts the 2026, 2027 and 2028 finals; month April 2027 (exact date: RFEF calendar)
# ADDING A NEW BIG GAME (the default from now on): add it to FT, FINALS, FN, FHOSTS, FFLAGS (+ FDT for es/pt/de), rebuild.
# When an organiser announces a sale date, change its "status" to ("opens", utc_iso, has_time, tz) and add a "window": the
# alerts job then emails every follower 24 h / 1 h / 5 min before, exactly like a club sale.

FT = {
    "ucl-final-2027": {"org": "UEFA", "conf": "UEFA", "sex": "m", "start": "2027-06-05", "end": "2027-06-05",
                       "buy": "https://www.uefa.com/tickets/", "site": "UEFA.com/tickets",
                       "src": "https://www.uefa.com/uefachampionsleague/news/029d-1eb2d5faf53c-d67c9fed04fa-1000--2027-uefa-champions-league-final-estadio-metropolitano-madrid/",
                       "status": ("tba",),
                       "timeline": [(("s", "spring-2027"), "fin_ballot", {}),
                                    (("m", "2027-05"), "fin_sf", {}),
                                    (("d", "2027-06-05"), "fin_day", {})],
                       "notes": [("fin_alloc", {}), ("only_site", {})]},
    "uel-final-2027": {"org": "UEFA", "conf": "UEFA", "sex": "m", "start": "2027-05-26", "end": "2027-05-26",
                       "buy": "https://www.uefa.com/tickets/", "site": "UEFA.com/tickets",
                       "src": "https://www.uefa.com/uefaeuropaleague/final/",
                       "status": ("tba",),
                       "timeline": [(("s", "spring-2027"), "fin_ballot", {}),
                                    (("d", "2027-05-06"), "fin_sf", {}),
                                    (("d", "2027-05-26"), "fin_day", {})],
                       "notes": [("fin_alloc", {}), ("only_site", {})]},
    "uecl-final-2027": {"org": "UEFA", "conf": "UEFA", "sex": "m", "start": "2027-06-02", "end": "2027-06-02",
                        "buy": "https://www.uefa.com/tickets/", "site": "UEFA.com/tickets",
                        "src": "https://www.uefa.com/uefaconferenceleague/final/",
                        "status": ("tba",),
                        "timeline": [(("s", "spring-2027"), "fin_ballot", {}),
                                     (("d", "2027-05-06"), "fin_sf", {}),
                                     (("d", "2027-06-02"), "fin_day", {})],
                        "notes": [("fin_alloc", {}), ("only_site", {})]},
    "supercopa-2027": {"org": "RFEF", "conf": "RFEF", "sex": "m", "start": "2027-02-02", "end": "2027-02-06",
                       "buy": "https://tickets.rfef.es/", "site": "tickets.rfef.es",
                       "src": "https://rfef.es/es/noticias/estambul-sede-de-la-supercopa-de-espana-2027",
                       "status": ("open", "2026-11-01"),
                       "timeline": [(("d", "2026-11-01"), "gen_open", {}),
                                    (("dt", "2027-02-02T19:00:00+00:00", "Europe/Madrid"), "sc_sf1", {}),
                                    (("dt", "2027-02-03T19:00:00+00:00", "Europe/Madrid"), "sc_sf2", {}),
                                    (("dt", "2027-02-06T19:00:00+00:00", "Europe/Madrid"), "sc_final", {})],
                       "notes": [("sc_portal", {}), ("only_site", {})]},
    "copa-final-2027": {"org": "RFEF", "conf": "RFEF", "sex": "m", "start": "2027-04", "end": "2027-04",
                        "buy": "https://tickets.rfef.es/", "site": "tickets.rfef.es",
                        "src": "https://rfef.es/es/noticias/la-cartuja-de-sevilla-sera-la-sede-de-las-proximas-tres-finales-de-la-copa-del-rey-mapfre",
                        "status": ("tba",),
                        "timeline": [(("m", "2027-03"), "cdr_sf", {}),
                                     (("m", "2027-04"), "cdr_final", {})],
                        "notes": [("cdr_alloc", {}), ("only_site", {})]},
}
FINALS = ["supercopa-2027", "copa-final-2027", "uel-final-2027", "uecl-final-2027", "ucl-final-2027"]

FFLAGS = {"ucl-final-2027": ["ES"], "uel-final-2027": ["DE"], "uecl-final-2027": ["TR"], "supercopa-2027": ["ES", "TR"], "copa-final-2027": ["ES"]}

FN = {  # name, url segment (no clash with the club-competition hubs such as champions-league-tickets)
    "ucl-final-2027": {"en": ("Champions League final 2027", "champions-league-final-2027-tickets"), "es": ("Final de la Champions League 2027", "entradas-final-champions-league-2027"),
                       "pt": ("Final da Champions League 2027", "ingressos-final-champions-league-2027"), "it": ("Finale di Champions League 2027", "biglietti-finale-champions-league-2027"),
                       "fr": ("Finale de la Ligue des champions 2027", "billets-finale-ligue-des-champions-2027"), "de": ("Champions-League-Finale 2027", "champions-league-finale-2027-tickets"),
                       "tr": ("2027 Şampiyonlar Ligi finali", "sampiyonlar-ligi-finali-2027-biletleri"), "ar": ("نهائي دوري أبطال أوروبا 2027", "champions-league-final-2027-tickets")},
    "uel-final-2027": {"en": ("Europa League final 2027", "europa-league-final-2027-tickets"), "es": ("Final de la Europa League 2027", "entradas-final-europa-league-2027"),
                       "pt": ("Final da Liga Europa 2027", "ingressos-final-liga-europa-2027"), "it": ("Finale di Europa League 2027", "biglietti-finale-europa-league-2027"),
                       "fr": ("Finale de la Ligue Europa 2027", "billets-finale-ligue-europa-2027"), "de": ("Europa-League-Finale 2027", "europa-league-finale-2027-tickets"),
                       "tr": ("2027 Avrupa Ligi finali", "avrupa-ligi-finali-2027-biletleri"), "ar": ("نهائي الدوري الأوروبي 2027", "europa-league-final-2027-tickets")},
    "uecl-final-2027": {"en": ("Conference League final 2027", "conference-league-final-2027-tickets"), "es": ("Final de la Conference League 2027", "entradas-final-conference-league-2027"),
                        "pt": ("Final da Conference League 2027", "ingressos-final-conference-league-2027"), "it": ("Finale di Conference League 2027", "biglietti-finale-conference-league-2027"),
                        "fr": ("Finale de la Ligue Conférence 2027", "billets-finale-ligue-conference-2027"), "de": ("Conference-League-Finale 2027", "conference-league-finale-2027-tickets"),
                        "tr": ("2027 Konferans Ligi finali", "konferans-ligi-finali-2027-biletleri"), "ar": ("نهائي دوري المؤتمر الأوروبي 2027", "conference-league-final-2027-tickets")},
    "supercopa-2027": {"en": ("Spanish Super Cup 2027", "spanish-super-cup-2027-tickets"), "es": ("Supercopa de España 2027", "entradas-supercopa-de-espana-2027"),
                       "pt": ("Supercopa da Espanha 2027", "ingressos-supercopa-da-espanha-2027"), "it": ("Supercoppa di Spagna 2027", "biglietti-supercoppa-di-spagna-2027"),
                       "fr": ("Supercoupe d'Espagne 2027", "billets-supercoupe-d-espagne-2027"), "de": ("Spanischer Supercup 2027", "spanischer-supercup-2027-tickets"),
                       "tr": ("2027 İspanya Süper Kupası", "ispanya-super-kupasi-2027-biletleri"), "ar": ("كأس السوبر الإسباني 2027", "spanish-super-cup-2027-tickets")},
    "copa-final-2027": {"en": ("Copa del Rey final 2027", "copa-del-rey-final-2027-tickets"), "es": ("Final de la Copa del Rey 2027", "entradas-final-copa-del-rey-2027"),
                        "pt": ("Final da Copa do Rei 2027", "ingressos-final-copa-do-rei-2027"), "it": ("Finale di Copa del Rey 2027", "biglietti-finale-copa-del-rey-2027"),
                        "fr": ("Finale de la Coupe du Roi 2027", "billets-finale-coupe-du-roi-2027"), "de": ("Copa-del-Rey-Finale 2027", "copa-del-rey-finale-2027-tickets"),
                        "tr": ("2027 İspanya Kral Kupası finali", "ispanya-kral-kupasi-finali-2027-biletleri"), "ar": ("نهائي كأس ملك إسبانيا 2027", "copa-del-rey-final-2027-tickets")},
}

FDT = {  # "of the <final>" with the right article (es/pt templates use {dt}; de: accusative after "für")
    "es": {"ucl-final-2027": "de la final de la Champions League 2027", "uel-final-2027": "de la final de la Europa League 2027",
           "uecl-final-2027": "de la final de la Conference League 2027", "supercopa-2027": "de la Supercopa de España 2027", "copa-final-2027": "de la final de la Copa del Rey 2027"},
    "pt": {"ucl-final-2027": "da final da Champions League 2027", "uel-final-2027": "da final da Liga Europa 2027",
           "uecl-final-2027": "da final da Conference League 2027", "supercopa-2027": "da Supercopa da Espanha 2027", "copa-final-2027": "da final da Copa do Rei 2027"},
    "de": {"ucl-final-2027": "das Champions-League-Finale 2027", "uel-final-2027": "das Europa-League-Finale 2027",
           "uecl-final-2027": "das Conference-League-Finale 2027", "supercopa-2027": "den Spanischen Supercup 2027", "copa-final-2027": "das Copa-del-Rey-Finale 2027"},
}

FHOSTS = {
    "ucl-final-2027": {"en": "Estadio Metropolitano, Madrid (home of Atlético de Madrid)", "es": "Estadio Metropolitano, Madrid (estadio del Atlético de Madrid)",
                       "pt": "Estádio Metropolitano, Madri (casa do Atlético de Madrid)", "it": "Estadio Metropolitano, Madrid (stadio dell'Atlético de Madrid)",
                       "fr": "Estadio Metropolitano, Madrid (stade de l'Atlético de Madrid)", "de": "Estadio Metropolitano, Madrid (Stadion von Atlético Madrid)",
                       "tr": "Estadio Metropolitano, Madrid (Atlético Madrid'in stadı)", "ar": "ملعب ميتروبوليتانو، مدريد (ملعب أتلتيكو مدريد)"},
    "uel-final-2027": {"en": "Stadion Frankfurt, Frankfurt (home of Eintracht Frankfurt)", "es": "Stadion Frankfurt, Fráncfort (estadio del Eintracht)",
                       "pt": "Stadion Frankfurt, Frankfurt (casa do Eintracht)", "it": "Stadion Frankfurt, Francoforte (stadio dell'Eintracht)",
                       "fr": "Stadion Frankfurt, Francfort (stade de l'Eintracht)", "de": "Stadion Frankfurt, Frankfurt am Main (Heimat der Eintracht)",
                       "tr": "Stadion Frankfurt, Frankfurt (Eintracht Frankfurt'un stadı)", "ar": "ملعب فرانكفورت، فرانكفورت (ملعب آينتراخت فرانكفورت)"},
    "uecl-final-2027": {"en": "Beşiktaş Stadium, Istanbul", "es": "Estadio del Beşiktaş, Estambul", "pt": "Estádio do Beşiktaş, Istambul",
                        "it": "Stadio del Beşiktaş, Istanbul", "fr": "Stade de Beşiktaş, Istanbul", "de": "Beşiktaş-Stadion, Istanbul",
                        "tr": "Beşiktaş Stadyumu, İstanbul", "ar": "ملعب بشكتاش، إسطنبول"},
    "supercopa-2027": {"en": "Istanbul: Fenerbahçe and Beşiktaş stadiums (semi-finals), RAMS Park, Galatasaray (final)",
                       "es": "Estambul: estadios del Fenerbahçe y del Beşiktaş (semifinales), RAMS Park del Galatasaray (final)",
                       "pt": "Istambul: estádios do Fenerbahçe e do Beşiktaş (semifinais), RAMS Park do Galatasaray (final)",
                       "it": "Istanbul: stadi di Fenerbahçe e Beşiktaş (semifinali), RAMS Park del Galatasaray (finale)",
                       "fr": "Istanbul : stades de Fenerbahçe et de Beşiktaş (demi-finales), RAMS Park de Galatasaray (finale)",
                       "de": "Istanbul: Stadien von Fenerbahçe und Beşiktaş (Halbfinale), RAMS Park von Galatasaray (Finale)",
                       "tr": "İstanbul: Fenerbahçe ve Beşiktaş stadyumları (yarı finaller), Galatasaray'ın RAMS Park'ı (final)",
                       "ar": "إسطنبول: ملعبا فنربخشة وبشكتاش (نصف النهائي)، وملعب رامس بارك لغلطة سراي (النهائي)"},
    "copa-final-2027": {"en": "Estadio de La Cartuja, Seville", "es": "Estadio de La Cartuja, Sevilla", "pt": "Estádio de La Cartuja, Sevilha",
                        "it": "Estadio de La Cartuja, Siviglia", "fr": "Stade de La Cartuja, Séville", "de": "Estadio de La Cartuja, Sevilla",
                        "tr": "La Cartuja Stadyumu, Sevilla", "ar": "ملعب لا كارتوخا، إشبيلية"},
}

FSEASON = {"spring-2027": {"en": "spring 2027", "es": "primavera de 2027", "pt": "primeiro semestre de 2027", "it": "primavera 2027",
                           "fr": "printemps 2027", "de": "Frühjahr 2027", "tr": "2027 baharı", "ar": "ربيع 2027"}}

FP = {  # timeline phrases and notes for the finals (merged into nations.P)
    "en": {"fin_ballot": "UEFA public ballot on UEFA.com: usually opens in spring (dates not announced yet)",
           "fin_sf": "Semi-finals end: the two finalists are known and each club sells its own tickets to its members",
           "fin_day": "The final",
           "fin_alloc": "Most tickets go to the two finalist clubs, which sell them to their members; UEFA sells the rest to the public through a ballot on UEFA.com.",
           "sc_sf1": "Semi-final 1: FC Barcelona – Atlético de Madrid (Fenerbahçe stadium)", "sc_sf2": "Semi-final 2: Real Sociedad – Real Madrid (Beşiktaş stadium)",
           "sc_final": "Final (RAMS Park, Galatasaray)", "sc_portal": "Tickets for all three matches are sold on the RFEF's official portal, tickets.rfef.es.",
           "cdr_sf": "Semi-finals: the two finalists are known", "cdr_final": "Final at La Cartuja, Seville",
           "cdr_alloc": "Most tickets go to the two finalist clubs, which sell them to their members; each club announces its own sale."},
    "es": {"fin_ballot": "Sorteo público de la UEFA en UEFA.com: suele abrir en primavera (fechas aún sin anunciar)",
           "fin_sf": "Terminan las semifinales: se conocen los dos finalistas y cada club vende sus entradas a sus socios",
           "fin_day": "La final",
           "fin_alloc": "La mayoría de las entradas son para los dos clubes finalistas, que las venden a sus socios; la UEFA vende el resto al público mediante un sorteo en UEFA.com.",
           "sc_sf1": "Semifinal 1: FC Barcelona – Atlético de Madrid (estadio del Fenerbahçe)", "sc_sf2": "Semifinal 2: Real Sociedad – Real Madrid (estadio del Beşiktaş)",
           "sc_final": "Final (RAMS Park, Galatasaray)", "sc_portal": "Las entradas de los tres partidos se venden en el portal oficial de la RFEF, tickets.rfef.es.",
           "cdr_sf": "Semifinales: se conocen los dos finalistas", "cdr_final": "Final en La Cartuja, Sevilla",
           "cdr_alloc": "La mayoría de las entradas son para los dos clubes finalistas, que las venden a sus socios; cada club anuncia su propia venta."},
    "pt": {"fin_ballot": "Sorteio público da UEFA no UEFA.com: costuma abrir no primeiro semestre (datas ainda não anunciadas)",
           "fin_sf": "Fim das semifinais: os dois finalistas são conhecidos e cada clube vende os seus ingressos aos sócios",
           "fin_day": "A final",
           "fin_alloc": "A maioria dos ingressos vai para os dois clubes finalistas, que os vendem aos sócios; a UEFA vende o resto ao público por sorteio no UEFA.com.",
           "sc_sf1": "Semifinal 1: FC Barcelona – Atlético de Madrid (estádio do Fenerbahçe)", "sc_sf2": "Semifinal 2: Real Sociedad – Real Madrid (estádio do Beşiktaş)",
           "sc_final": "Final (RAMS Park, Galatasaray)", "sc_portal": "Os ingressos dos três jogos são vendidos no portal oficial da RFEF, tickets.rfef.es.",
           "cdr_sf": "Semifinais: os dois finalistas são conhecidos", "cdr_final": "Final em La Cartuja, Sevilha",
           "cdr_alloc": "A maioria dos ingressos vai para os dois clubes finalistas, que os vendem aos sócios; cada clube anuncia a sua própria venda."},
    "it": {"fin_ballot": "Sorteggio pubblico UEFA su UEFA.com: di solito apre in primavera (date non ancora annunciate)",
           "fin_sf": "Finiscono le semifinali: si conoscono le due finaliste e ogni club vende i suoi biglietti ai propri soci",
           "fin_day": "La finale",
           "fin_alloc": "La maggior parte dei biglietti va ai due club finalisti, che li vendono ai propri soci; la UEFA vende il resto al pubblico con un sorteggio su UEFA.com.",
           "sc_sf1": "Semifinale 1: FC Barcelona – Atlético de Madrid (stadio del Fenerbahçe)", "sc_sf2": "Semifinale 2: Real Sociedad – Real Madrid (stadio del Beşiktaş)",
           "sc_final": "Finale (RAMS Park, Galatasaray)", "sc_portal": "I biglietti delle tre partite si vendono sul portale ufficiale della RFEF, tickets.rfef.es.",
           "cdr_sf": "Semifinali: si conoscono le due finaliste", "cdr_final": "Finale a La Cartuja, Siviglia",
           "cdr_alloc": "La maggior parte dei biglietti va ai due club finalisti, che li vendono ai propri soci; ogni club annuncia la propria vendita."},
    "fr": {"fin_ballot": "Tirage au sort public de l'UEFA sur UEFA.com : ouvre en général au printemps (dates pas encore annoncées)",
           "fin_sf": "Fin des demi-finales : les deux finalistes sont connus et chaque club vend ses billets à ses abonnés et membres",
           "fin_day": "La finale",
           "fin_alloc": "La plupart des billets vont aux deux clubs finalistes, qui les vendent à leurs membres ; l'UEFA vend le reste au public par tirage au sort sur UEFA.com.",
           "sc_sf1": "Demi-finale 1 : FC Barcelone – Atlético de Madrid (stade de Fenerbahçe)", "sc_sf2": "Demi-finale 2 : Real Sociedad – Real Madrid (stade de Beşiktaş)",
           "sc_final": "Finale (RAMS Park, Galatasaray)", "sc_portal": "Les billets des trois matchs sont vendus sur le portail officiel de la RFEF, tickets.rfef.es.",
           "cdr_sf": "Demi-finales : les deux finalistes sont connus", "cdr_final": "Finale à La Cartuja, Séville",
           "cdr_alloc": "La plupart des billets vont aux deux clubs finalistes, qui les vendent à leurs membres ; chaque club annonce sa propre vente."},
    "de": {"fin_ballot": "Öffentliche UEFA-Verlosung auf UEFA.com: startet meist im Frühjahr (Termine noch nicht bekannt)",
           "fin_sf": "Ende der Halbfinals: Die beiden Finalisten stehen fest, jeder Klub verkauft seine Tickets an die eigenen Mitglieder",
           "fin_day": "Das Finale",
           "fin_alloc": "Die meisten Tickets gehen an die beiden Finalisten, die sie an ihre Mitglieder verkaufen; den Rest verkauft die UEFA per Verlosung auf UEFA.com.",
           "sc_sf1": "Halbfinale 1: FC Barcelona – Atlético Madrid (Fenerbahçe-Stadion)", "sc_sf2": "Halbfinale 2: Real Sociedad – Real Madrid (Beşiktaş-Stadion)",
           "sc_final": "Finale (RAMS Park, Galatasaray)", "sc_portal": "Tickets für alle drei Spiele gibt es im offiziellen RFEF-Portal tickets.rfef.es.",
           "cdr_sf": "Halbfinale: Die beiden Finalisten stehen fest", "cdr_final": "Finale in La Cartuja, Sevilla",
           "cdr_alloc": "Die meisten Tickets gehen an die beiden Finalisten, die sie an ihre Mitglieder verkaufen; jeder Klub gibt seinen eigenen Verkauf bekannt."},
    "tr": {"fin_ballot": "UEFA.com'da UEFA genel bilet çekilişi: genelde baharda açılır (tarihler henüz açıklanmadı)",
           "fin_sf": "Yarı finaller biter: iki finalist belli olur, her kulüp kendi biletlerini üyelerine satar",
           "fin_day": "Final",
           "fin_alloc": "Biletlerin çoğu iki finalist kulübe gider ve kulüpler bunları üyelerine satar; kalanını UEFA, UEFA.com'daki çekilişle seyircilere satar.",
           "sc_sf1": "Yarı final 1: FC Barcelona – Atlético Madrid (Fenerbahçe stadı)", "sc_sf2": "Yarı final 2: Real Sociedad – Real Madrid (Beşiktaş stadı)",
           "sc_final": "Final (RAMS Park, Galatasaray)", "sc_portal": "Üç maçın biletleri de RFEF'in resmî portalı tickets.rfef.es'te satılıyor.",
           "cdr_sf": "Yarı finaller: iki finalist belli olur", "cdr_final": "Final, La Cartuja (Sevilla)",
           "cdr_alloc": "Biletlerin çoğu iki finalist kulübe gider ve kulüpler bunları üyelerine satar; her kulüp kendi satışını duyurur."},
    "ar": {"fin_ballot": "سحب الاتحاد الأوروبي العام على UEFA.com: يُفتح عادةً في الربيع (لم تُعلن المواعيد بعد)",
           "fin_sf": "نهاية نصف النهائي: يُعرف المتأهلان ويبيع كل نادٍ تذاكره لأعضائه",
           "fin_day": "المباراة النهائية",
           "fin_alloc": "تذهب معظم التذاكر إلى الناديين المتأهلين ليبيعاها لأعضائهما، ويبيع الاتحاد الأوروبي الباقي للجمهور عبر سحب على UEFA.com.",
           "sc_sf1": "نصف النهائي 1: برشلونة ضد أتلتيكو مدريد (ملعب فنربخشة)", "sc_sf2": "نصف النهائي 2: ريال سوسيداد ضد ريال مدريد (ملعب بشكتاش)",
           "sc_final": "النهائي (رامس بارك، غلطة سراي)", "sc_portal": "تُباع تذاكر المباريات الثلاث عبر البوابة الرسمية للاتحاد الإسباني tickets.rfef.es.",
           "cdr_sf": "نصف النهائي: يُعرف المتأهلان", "cdr_final": "النهائي في لا كارتوخا، إشبيلية",
           "cdr_alloc": "تذهب معظم التذاكر إلى الناديين المتأهلين ليبيعاها لأعضائهما، ويعلن كل نادٍ موعد بيعه."},
}

FHUB = {  # the "Finals and big games" hub
    "en": {"seg": "finals-tickets", "crumb": "Finals and big games", "h1": "Football finals tickets: when they go on sale",
           "lede": "Champions League, Europa League and Conference League finals, Copa del Rey final and Spanish Super Cup. We read the organisers' official ticket pages and email you before each sale or ballot opens.",
           "desc": "When tickets for the big football finals go on sale: Champions League final 2027 in Madrid, Europa League, Conference League, Copa del Rey, Spanish Super Cup. Free email alerts.",
           "next_h": "Tickets on sale now or soon", "all_h": "Every final", "others": "Other finals and big games", "hub_card_sub": "{n} finals and big games"},
    "es": {"seg": "entradas-finales", "crumb": "Finales y grandes partidos", "h1": "Entradas para las finales: cuándo salen a la venta",
           "lede": "Finales de la Champions, la Europa League y la Conference League, final de la Copa del Rey y Supercopa de España. Leemos las webs oficiales de entradas de los organizadores y te avisamos por email antes de que abra cada venta o sorteo.",
           "desc": "Cuándo salen las entradas de las grandes finales: final de la Champions 2027 en Madrid, Europa League, Conference League, Copa del Rey y Supercopa. Avisos gratis por email.",
           "next_h": "A la venta ya o muy pronto", "all_h": "Todas las finales", "others": "Otras finales y grandes partidos", "hub_card_sub": "{n} finales y grandes partidos"},
    "pt": {"seg": "ingressos-finais", "crumb": "Finais e grandes jogos", "h1": "Ingressos para as finais: quando saem à venda",
           "lede": "Finais da Champions League, da Liga Europa e da Conference League, final da Copa do Rei e Supercopa da Espanha. Lemos os sites oficiais de ingressos dos organizadores e avisamos você por e-mail antes de cada venda ou sorteio abrir.",
           "desc": "Quando saem os ingressos das grandes finais: final da Champions 2027 em Madri, Liga Europa, Conference League, Copa do Rei e Supercopa da Espanha. Alertas grátis por e-mail.",
           "next_h": "À venda agora ou em breve", "all_h": "Todas as finais", "others": "Outras finais e grandes jogos", "hub_card_sub": "{n} finais e grandes jogos"},
    "it": {"seg": "biglietti-finali", "crumb": "Finali e big match", "h1": "Biglietti per le finali: quando escono",
           "lede": "Finali di Champions League, Europa League e Conference League, finale di Copa del Rey e Supercoppa di Spagna. Leggiamo le pagine ufficiali dei biglietti degli organizzatori e ti scriviamo prima che apra ogni vendita o sorteggio.",
           "desc": "Quando escono i biglietti delle grandi finali: finale di Champions 2027 a Madrid, Europa League, Conference League, Copa del Rey e Supercoppa di Spagna. Avvisi gratis.",
           "next_h": "In vendita ora o a breve", "all_h": "Tutte le finali", "others": "Altre finali e big match", "hub_card_sub": "{n} finali e big match"},
    "fr": {"seg": "billets-finales", "crumb": "Finales et grands matchs", "h1": "Billets pour les finales : quand ils sont mis en vente",
           "lede": "Finales de la Ligue des champions, de la Ligue Europa et de la Ligue Conférence, finale de la Coupe du Roi et Supercoupe d'Espagne. Nous lisons les pages billetterie officielles des organisateurs et vous écrivons avant chaque vente ou tirage au sort.",
           "desc": "Quand les billets des grandes finales sont mis en vente : finale de la Ligue des champions 2027 à Madrid, Ligue Europa, Ligue Conférence, Coupe du Roi, Supercoupe d'Espagne. Alertes gratuites.",
           "next_h": "En vente maintenant ou bientôt", "all_h": "Toutes les finales", "others": "Autres finales et grands matchs", "hub_card_sub": "{n} finales et grands matchs"},
    "de": {"seg": "finale-tickets", "crumb": "Endspiele und Topspiele", "h1": "Tickets für die Endspiele: wann der Verkauf startet",
           "lede": "Finale der Champions League, der Europa League und der Conference League, Copa-del-Rey-Finale und Spanischer Supercup. Wir lesen die offiziellen Ticketseiten der Veranstalter und schreiben dir, bevor ein Verkauf oder eine Verlosung startet.",
           "desc": "Wann es Tickets für die großen Endspiele gibt: Champions-League-Finale 2027 in Madrid, Europa League, Conference League, Copa del Rey, Spanischer Supercup. Kostenlose E-Mail-Alerts.",
           "next_h": "Jetzt oder bald im Verkauf", "all_h": "Alle Endspiele", "others": "Weitere Endspiele und Topspiele", "hub_card_sub": "{n} Endspiele und Topspiele"},
    "tr": {"seg": "final-biletleri", "crumb": "Finaller ve büyük maçlar", "h1": "Final biletleri ne zaman satışa çıkıyor",
           "lede": "Şampiyonlar Ligi, Avrupa Ligi ve Konferans Ligi finalleri, İspanya Kral Kupası finali ve İspanya Süper Kupası. Organizatörlerin resmî bilet sayfalarını okuyor, her satış veya çekiliş açılmadan önce sana e-posta gönderiyoruz.",
           "desc": "Büyük finallerin biletleri ne zaman satışa çıkıyor: Madrid'deki 2027 Şampiyonlar Ligi finali, Avrupa Ligi, Konferans Ligi, Kral Kupası, İspanya Süper Kupası. Ücretsiz uyarılar.",
           "next_h": "Şimdi veya yakında satışta", "all_h": "Tüm finaller", "others": "Diğer finaller ve büyük maçlar", "hub_card_sub": "{n} final ve büyük maç"},
    "ar": {"seg": "finals-tickets", "crumb": "النهائيات والمباريات الكبرى", "h1": "تذاكر النهائيات: متى تُطرح للبيع",
           "lede": "نهائيات دوري أبطال أوروبا والدوري الأوروبي ودوري المؤتمر، ونهائي كأس ملك إسبانيا، وكأس السوبر الإسباني. نقرأ صفحات التذاكر الرسمية للمنظمين ونراسلك قبل فتح كل بيع أو سحب.",
           "desc": "متى تُطرح تذاكر النهائيات الكبرى: نهائي دوري الأبطال 2027 في مدريد، والدوري الأوروبي، ودوري المؤتمر، وكأس الملك، والسوبر الإسباني. تنبيهات مجانية بالبريد.",
           "next_h": "متاحة الآن أو قريبًا", "all_h": "كل النهائيات", "others": "نهائيات ومباريات كبرى أخرى", "hub_card_sub": "{n} نهائيات ومباريات كبرى"},
}

FORG_AR = {"RFEF": "الاتحاد الإسباني لكرة القدم"}


def register(n):
    """Merge the finals into the nations module (called at the end of nations.py)."""
    n.T.update(FT)
    n.N.update(FN)
    n.HOSTS.update(FHOSTS)
    n.FLAGS.update(FFLAGS)
    n.SEASON.update(FSEASON)
    n.ORG_AR.update(FORG_AR)
    for lang, d in FDT.items():
        n.DT.setdefault(lang, {}).update(d)
    for lang, d in FP.items():
        n.P[lang].update(d)
