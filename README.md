# Lumières au réveil, pour Home Assistant

Intégration avec carte incluse : quand le réveil d'un iPhone sonne, les lumières choisies s'allument, chacune à sa luminosité.

![Prêt, lumières allumées et réglages](images/apercu.png)

## Installation avec HACS

[![Ouvrir dans HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Zeyik77&repository=ha-lumieres-au-reveil&category=integration)

1. Toucher le bouton, ou dans HACS : menu ⋮ → Dépôts personnalisés, coller `https://github.com/Zeyik77/ha-lumieres-au-reveil`, type **Intégration**.
2. Télécharger **Lumières au réveil**, puis redémarrer Home Assistant.
3. Paramètres → Appareils et services → Ajouter une intégration → **Lumières au réveil**, puis valider. Il n'y a rien à remplir.
4. Sur un tableau de bord : Ajouter une carte → **Lumières au réveil**. Recharger la page si elle n'apparaît pas.
5. Toucher la roue crantée de la carte pour choisir les lumières, les personnes, la plage horaire et les conditions.

Installation manuelle : copier `custom_components/reveil` dans `/config/custom_components/`, redémarrer, puis reprendre à l'étape 3.

```yaml
type: custom:reveil-card
compact: false   # true : sans la liste des lumières
```

## Réglage sur chaque iPhone

C'est l'app **Raccourcis** qui prévient Home Assistant. Il faut l'application Home Assistant connectée sur chaque iPhone. Le nom exact des menus peut changer un peu selon la version d'iOS.

1. Raccourcis → Automatisation → **+** → **Alarme**.
2. Cocher **Sonne** (et décocher « Est arrêtée »), choisir **N'importe laquelle** ou une alarme précise, puis **Exécuter immédiatement**. Si « Sonne » n'est pas proposé, cocher **Est arrêtée** et **Est reportée**.
3. Ajouter l'action Home Assistant **Perform action** et choisir `reveil.wake`.
4. Coller dans **Action data** le texte donné par « Relier un iPhone », à la fin des réglages de la carte :

```json
{"person":"person.thomas"}
```

Pour le réveil du programme Sommeil d'Apple, s'il n'est pas dans la liste des alarmes, utiliser le déclencheur **Sommeil** → **Au réveil**.

Pour vérifier : lancer l'automatisation à la main pendant la plage horaire, ou mettre une alarme une minute plus tard. La carte affiche l'heure reçue et, si rien ne s'est allumé, la raison.

## Fonctionnement

- **Réglages** : ils sont tous sur la carte. Toute personne qui a accès au tableau de bord peut donc les changer.
- **Luminosité** : elle se règle pour chaque lumière, en dépliant la liste des lumières sur la carte (80 % au départ). Celles sans variation s'allument simplement. Une lumière déjà allumée garde son réglage.
- **Personnes** : celles dont le nom contient « MQTT » sont ignorées, ce sont des comptes techniques.
- **Plage horaire** : un réveil compte de 05:00 à 11:00 par défaut. Les deux heures se changent derrière la roue crantée ; en dehors, rien ne s'allume.
- **Le premier réveil allume tout** : tant qu'une de ces lumières reste allumée, le second réveil ne change rien. Si elles ont toutes été éteintes entre-temps, il les rallume.
- **Déjà jour** : rien ne s'allume après le lever du soleil. En été, c'est souvent le cas.
- **Absence** : d'après l'entité personne. Si sa présence est inconnue, elle est considérée comme présente.

## Entités et actions

| Nom | Contenu |
|---|---|
| `sensor.reveil_etat` | `pret`, `allume` ou `pause` |
| `switch.reveil_actif` | Éteint : les réveils n'allument rien |
| `button.reveil_essayer` | Allume tout de suite les lumières choisies |
| action `reveil.wake` | Le réveil de `person` sonne |
| action `reveil.configure` | Change un ou plusieurs réglages : `lights`, `levels`, `persons`, `start`, `end`, `skip_daylight`, `skip_away` |
| action `reveil.test` | Allume tout de suite les lumières choisies |

L'événement `reveil_evenement` part à chaque réveil (`person`, `result` : `allume`, `deja`, `jour`, `absent`, `pause`, `vide` ou `heure`).

## Publier une nouvelle version

1. Changer le numéro dans `manifest.json`, `const.py` et `reveil-card.js`, puis compléter `CHANGELOG.md`.
2. Pousser sur `main`. Si les tests passent, la version est publiée toute seule et HACS la propose.

## Licence

MIT
