# MCP sécurité + README client

Issue: #28

- [x] Tester puis coder le jeton : `Authorization: Bearer` comparé à `MCP_JETON`, sans fuite de temps (TDD)
- [x] Tester puis coder la garde des tools qui écrivent : refus sans jeton, prête pour #27 (TDD)
- [x] Tester puis coder la modération et les longueurs maximales des textes proposés (TDD)
- [x] Tester puis coder le balisage du texte des visiteurs renvoyé à l'IA (anti-injection de prompt) (TDD)
- [x] Brancher le jeton dans la route `/api/mcp`
- [x] Écrire le README client : brancher Claude Code ou Claude Desktop en 3 étapes
- [x] Brancher la sécurité dans les tools de #25 et #27 avec theolorio et Raji
- [x] Livrer : /sync livrer
