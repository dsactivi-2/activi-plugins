# Telefon

**Wichtig:** LiveKit verkauft nur Nummern aus den USA, und Anrufe nach draußen gehen damit nur auf Anfrage. Für eine deutsche Nummer braucht es
einen Telefonanbieter mit SIP-Trunk, zum Beispiel Telnyx oder Twilio. Dort sind für deutsche Nummern meist Nachweise nötig, das dauert.

| Schritt | Seite unter `https://docs.livekit.io` | Befehl zum Nachsehen |
|---|---|---|
| Anbieter verbinden | `/telephony/start/sip-trunk-setup`, `/telephony/start/providers/telnyx` | |
| Eingehend | `/telephony/accepting-calls/inbound-trunk` | `lk sip inbound list` |
| Nummer mit Agent verbinden | `/telephony/accepting-calls/dispatch-rule` | `lk sip dispatch list` |
| Ausgehend | `/telephony/making-calls/outbound-calls` | `lk sip outbound list` |
| Testanruf | `/telephony/testing` | |
| Einfach weiterleiten | `/telephony/features/transfers/cold` | |
| Mit Übergabe weiterleiten | `/telephony/features/transfers/warm` | |
| Anrufbeantworter erkennen | `/telephony/features/answering-machine-detection` | |
| Tasten | `/telephony/features/dtmf` | |

- Der Agent muss online sein, und `agent_name` in der Dispatch Rule muss genau dem in `src/agent.json` entsprechen.
- Ein Anrufbeantworter gilt technisch als „angenommen“. Ohne Erkennung redet der Agent mit ihm.
- Ausgehend zuerst nur an die eigene Nummer des Nutzers. Danach Höchstzahl, Uhrzeiten und Sperrliste einbauen.
- Werbeanrufe an Privatpersonen nur mit vorheriger, nachweisbarer Einwilligung. Gespräche nur mit Zustimmung aufnehmen.
  Zu Beginn sagen, dass es ein digitaler Assistent ist. Bei Unsicherheit einen Anwalt fragen lassen.
