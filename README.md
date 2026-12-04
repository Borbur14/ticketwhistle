# TicketWhistle open data

**[TicketWhistle](https://ticketwhistle.com)** tells football fans when tickets go on sale. It reads the official websites of 300+ clubs and the official ticket pages of FIFA, UEFA, CONMEBOL, Concacaf, AFC and CAF, around the clock, and emails fans 24 hours, 1 hour and 5 minutes before a sale opens. Made by fans, for fans. Free forever for one club and one national team.

This repository holds the data behind it: every ticket sale window the scanner finds (club, match, sale phase, opening time and the official source link), refreshed every 30 minutes by a GitHub Actions run.

## What is covered
- **Leagues:** [LaLiga](https://ticketwhistle.com/en/laliga-tickets.html), [Premier League](https://ticketwhistle.com/en/premier-league-tickets.html), [Serie A](https://ticketwhistle.com/en/serie-a-tickets.html), [Ligue 1](https://ticketwhistle.com/en/ligue-1-tickets.html), [Bundesliga](https://ticketwhistle.com/en/bundesliga-tickets.html), [MLS](https://ticketwhistle.com/en/mls-tickets.html), [Brasileirão](https://ticketwhistle.com/en/brasileirao-tickets.html), [Liga MX](https://ticketwhistle.com/en/liga-mx-tickets.html), Championship, Segunda División, Süper Lig, Primeira Liga, Eredivisie, Argentina and more.
- **Cups:** [Champions League](https://ticketwhistle.com/en/champions-league-tickets.html), Europa League, Conference League, Copa Libertadores, Copa Sudamericana.
- **National teams:** [all national-team tickets](https://ticketwhistle.com/en/national-teams-tickets.html), [World Cup 2030](https://ticketwhistle.com/en/world-cup-2030-tickets.html), [Women's World Cup 2027](https://ticketwhistle.com/en/womens-world-cup-2027-tickets.html), [Spain](https://ticketwhistle.com/en/spain-national-team-tickets.html), [England](https://ticketwhistle.com/en/england-national-team-tickets.html) and 30+ more teams.
- **Big matches:** [El Clásico](https://ticketwhistle.com/en/matches/el-clasico-tickets.html), [North London derby](https://ticketwhistle.com/en/matches/north-london-derby-tickets.html), [Manchester derby](https://ticketwhistle.com/en/matches/manchester-derby-tickets.html), [Milan derby](https://ticketwhistle.com/en/matches/milan-derby-tickets.html) and more.

## Guides
- [When do football tickets go on sale?](https://ticketwhistle.com/en/guides/when-football-tickets-go-on-sale.html)
- [How to buy football tickets, club by club](https://ticketwhistle.com/en/guides/how-to-buy-football-tickets.html)
- [Football ticket ballots: which clubs use them](https://ticketwhistle.com/en/guides/football-ticket-ballots.html)
- [Football ticket alerts compared](https://ticketwhistle.com/en/guides/football-ticket-alerts-compared.html)
- En español: [¿Cuándo salen a la venta las entradas de fútbol?](https://ticketwhistle.com/es/guias/cuando-salen-a-la-venta-las-entradas-de-futbol.html) · [Entradas de selecciones](https://ticketwhistle.com/es/entradas-selecciones.html)

## Use the data
- Open API: [clubs](https://ticketwhistle.com/api/v1/clubs.json), [sale windows](https://ticketwhistle.com/api/v1/windows.json), [OpenAPI](https://ticketwhistle.com/openapi.json)
- MCP server for AI assistants: `https://ticketwhistle.com/mcp` ([set-up](https://ticketwhistle.com/en/legal/developers.html), [GitHub](https://github.com/Borbur14/ticketwhistle-mcp))
- [llms.txt](https://ticketwhistle.com/llms.txt) · [RSS of new sales](https://ticketwhistle.com/feed.xml)

Every sale links its official club or organiser source. TicketWhistle never sells tickets: always buy on the official website.
