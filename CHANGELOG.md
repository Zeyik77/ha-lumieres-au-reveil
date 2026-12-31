# Versions

## 1.4.1

- Heures au format « 07:30 ».

## 1.4.0

- Carte allégée : « Essayer » et la mise en pause passent en haut des réglages. En pause, un bouton « Reprendre » apparaît sur la carte.
- Lumières sur une seule ligne chacune, avec un curseur fin.

## 1.3.1

- Le dépôt GitHub s'appelle maintenant `ha-lumieres-au-reveil` ; liens mis à jour.

## 1.3.0

- L'intégration s'appelle maintenant « Lumières au réveil ». Les noms techniques ne changent pas (`reveil.wake`, `custom:reveil-card`, entités) : rien à refaire sur les iPhone ni sur le tableau de bord.
- Réglages plus compacts, regroupés en quatre blocs, avec le mode d'emploi iPhone replié.
- L'onglet « Réveils », resté seul, disparaît : la roue crantée est à côté des boutons.
- Conditions formulées dans l'autre sens, sans changement de fonctionnement : « Allumer seulement s'il fait encore nuit, si la personne est à la maison ».

## 1.2.0

- Une luminosité par lumière, dans la liste dépliante des lumières. Elle remplace le curseur commun et `number.reveil_intensite`, dont la valeur est reprise au départ.
- Le contenu de l'onglet iPhone passe à la fin des réglages.
- Les comptes techniques MQTT ne sont plus proposés parmi les personnes.
- Correction : après une extinction à la main, un nouveau réveil rallume les lumières le jour même, et la carte n'affiche plus « Lumières allumées ».

## 1.1.0

- Tous les réglages se font sur la carte, derrière la roue crantée : lumières, personnes, plage horaire et conditions.
- Installation en un appui, sans formulaire. Les réglages de la version 1.0.0 sont conservés.

## 1.0.0

Première version.

- Les lumières choisies s'allument quand le réveil d'un iPhone sonne, à l'intensité réglée sur la carte.
- Le premier réveil allume tout, le second ne change rien.
- Plage horaire réglable : en dehors, un réveil n'allume rien.
- Rien ne s'allume s'il fait déjà jour ou si la personne est absente.
- Carte avec la dernière sonnerie de chacun, l'intensité, un essai, la mise en pause et le texte à coller dans Raccourcis.
