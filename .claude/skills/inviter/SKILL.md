---
name: inviter
description: Réservé à Raji (owner) - liste les demandes d'accès ouvertes par /setup et, après son accord, invite chaque membre sur dark-brain et sur l'appli Nuit-de-l-info-2026 (écriture), et sur le corpus benoit-ferrere-rag (lecture).
---

# /inviter — envoyer les invitations

1. `gh api user --jq .login` doit valoir `Rajirahoui`. Sinon : « Seul Raji peut inviter. Ta demande est déjà partie avec /setup. » et arrête-toi.
2. Demandes ouvertes :
   `gh issue list -R Rajirahoui/dark-brain --state open --search "Accès in:title" --json number,title,author --jq '.[] | select(.title | startswith("Accès @")) | "\(.number) \(.author.login) \(.title)"'` (le filtre écarte les tâches dont le titre contient « accès »)
   Le pseudo à inviter est **l'auteur** de l'issue (pas le texte du titre). Aucune demande → dis-le et arrête-toi.
3. Montre la liste, puis demande avec AskUserQuestion (choix multiples, 4 pseudos par question au plus, plusieurs questions si besoin) **qui inviter**. Rien n'est envoyé sans ce choix : chaque invitation envoie un mail GitHub.
4. Pour chaque pseudo choisi :
   ```bash
   gh api -X PUT repos/Rajirahoui/dark-brain/collaborators/<pseudo> -f permission=push
   gh api -X PUT repos/Rajirahoui/Nuit-de-l-info-2026/collaborators/<pseudo> -f permission=push
   gh api -X PUT repos/Rajirahoui/benoit-ferrere-rag/collaborators/<pseudo>
   gh issue close <n> -R Rajirahoui/dark-brain --comment "Invitation envoyée. Relance /setup : il l'accepte pour toi."
   ```
   Corpus : dépôt **personnel**, GitHub n'y connaît pas le rôle lecture (`permission=pull` → 422) ; l'invité a donc l'écriture : rappelle-lui la règle 7 (corpus en lecture seule). Code 204 = déjà membre, rien d'envoyé.
   Si l'un des trois `gh api -X PUT` échoue : **ne ferme pas** l'issue, note l'erreur, passe au pseudo suivant.
5. Pseudo non retenu : laisse l'issue ouverte, ne commente rien.
6. Résume : invités, laissés en attente, erreurs (pseudo introuvable, déjà membre).
