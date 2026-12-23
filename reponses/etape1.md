# Étape 1 — Découvrir ROS 2 · Tuto 06

Pour chaque palier atteint : les commandes utilisées, vos réponses aux questions de l'énoncé et une capture si elle est demandée. Laissez vides les paliers que vous n'avez pas faits.

## 🥉 Bronze — nœuds et topics de turtlesim

Commandes utilisées :

```bash
ros2 run turtlesim turtlesim_node
ros2 run turtlesim turtle_teleop_key
ros2 node list
ros2 node info /turtlesim
ros2 topic list
ros2 topic echo /turtle1/pose
ros2 topic echo /turtle1/cmd_vel
ros2 topic info /turtle1/cmd_vel
ros2 interface show geometry_msgs/msg/Twist
ros2 topic hz /turtle1/pose
rqt_graph 
```

Réponses aux questions :

**Question 1.** Deux programmes (deux nœuds) tournent. `turtlesim_node` (nœud `/turtlesim`) affiche la tortue dans la fenêtre. `turtle_teleop_key` (nœud `/teleop_turtle`) lit les flèches du clavier.

**Question 2.** `/turtlesim` reçoit les ordres de vitesse sur le topic `/turtle1/cmd_vel` et publie la position de la tortue sur `/turtle1/pose`. Exemple de service : `/spawn` (aussi `/clear`, `/turtle1/set_pen`). Action : `/turtle1/rotate_absolute`.

**Question 3.** Le type est `geometry_msgs/msg/Twist`. Il a deux champs principaux, `linear` et `angular`, chacun de type `Vector3` (sous-champs `x`, `y`, `z`). La télécommande utilise `linear.x` (avancer/reculer) et `angular.z` (tourner).

**Question 4.** `/turtle1/pose` décrit l'état de la tortue : le simulateur le publie en continu (environ 60 Hz), même si elle ne bouge pas. `/turtle1/cmd_vel` transporte des ordres : la télécommande ne les publie que lorsqu'on appuie sur une touche.

**Question 5.**

![Graphe de calcul rqt_graph](images/etape1_graphe.png)

`/teleop_turtle` publie des messages sur le topic `/turtle1/cmd_vel` et `/turtlesim` s'y abonne. Le graphe montre aussi l'action `/turtle1/rotate_absolute` : `/turtlesim` publie son avancement (`feedback`, `status`) et `/teleop_turtle` le reçoit.


## 🥈 Argent — topic pub, service, paramètre

Commandes utilisées :

```bash
# Étape 5 : publier sur un topic
ros2 topic pub --once /turtle1/cmd_vel geometry_msgs/msg/Twist "{linear: {x: 2.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 1.8}}"
ros2 topic pub --rate 1 /turtle1/cmd_vel geometry_msgs/msg/Twist "{linear: {x: 2.0}, angular: {z: 1.8}}"
ros2 topic pub --rate 1 /turtle1/cmd_vel geometry_msgs/msg/Twist "{linear: {x: 2.0}, angular: {z: -1.8}}"
ros2 topic pub --once /turtle1/cmd_vel geometry_msgs/msg/Twist "{linear: {y: 2.0}}"

# Étape 6 : services
ros2 service list
ros2 service type /spawn
ros2 interface show turtlesim/srv/Spawn
ros2 service call /spawn turtlesim/srv/Spawn "{x: 2.0, y: 2.0, theta: 0.2, name: 'turtle2'}"
ros2 service call /turtle1/set_pen turtlesim/srv/SetPen "{r: 255, g: 0, b: 0, width: 5, 'off': 0}"
ros2 service call /clear std_srvs/srv/Empty
ros2 topic list

# Étape 7 : paramètres
ros2 param list /turtlesim
ros2 param get /turtlesim background_r
ros2 param set /turtlesim background_r 0
ros2 param set /turtlesim background_g 150
ros2 param set /turtlesim background_b 100

# Étape 8 : action
ros2 action list
ros2 interface show turtlesim/action/RotateAbsolute
ros2 action send_goal /turtle1/rotate_absolute turtlesim/action/RotateAbsolute "{theta: 1.57}" --feedback
```


Réponses aux questions :

**Question 6.** Le signe de `angular.z` donne le sens de rotation : positif = vers la gauche (sens antihoraire), négatif = vers la droite (sens horaire). Sa valeur donne la vitesse de rotation en rad/s : plus elle est grande, plus la tortue tourne vite, donc plus le cercle est serré. Avec une valeur non nulle pour `linear.y`, la tortue ne bouge pas : par défaut, elle ne sait avancer que dans son axe (`linear.x`). Le paramètre `holonomic` de turtlesim, à `false` par défaut, commande ce comportement. Une voiture ne peut pas non plus se déplacer latéralement. Seuls des robots à roues omnidirectionnelles (roues mecanum) le peuvent.

**Question 7.** Avec `turtle2` sont apparus les topics `/turtle2/cmd_vel`, `/turtle2/pose` et `/turtle2/color_sensor`. Pour la faire avancer, on publie sur `/turtle2/cmd_vel`, par exemple : `ros2 topic pub --once /turtle2/cmd_vel geometry_msgs/msg/Twist "{linear: {x: 2.0}}"`.

**Question 8.** Pour obtenir un fond vert turquoise, j'ai utilisé `ros2 param set /turtlesim background_r 0`, puis `background_g 150` et `background_b 100`. Si la couleur ne change pas tout de suite, j'appelle le service `/clear`.

**Question 9.** Faire pivoter la tortue prend du temps. Un service ne renvoie qu'une réponse à la fin, sans information pendant l'exécution, et on ne peut pas l'annuler. Une action envoie un but, renvoie des retours (`Feedback`, angle restant) pendant la rotation, puis un résultat, et peut être annulée. Exemple sur un vrai robot : la navigation vers un point (aller à la cuisine), ou le déplacement d'un bras vers une position.

## 🥇 Or — figure dessinée en ligne de commande

Commandes utilisées :

```bash
# 0. Effacer les traces
ros2 service call /clear std_srvs/srv/Empty

# 1. Lever le crayon et placer la tortue au sommet de l'étoile
ros2 service call /turtle1/set_pen turtlesim/srv/SetPen "{r: 255, g: 0, b: 0, width: 3, 'off': 1}"
ros2 service call /turtle1/teleport_absolute turtlesim/srv/TeleportAbsolute "{x: 5.544, y: 9.16, theta: 1.2566}"

# 2. Baisser le crayon
ros2 service call /turtle1/set_pen turtlesim/srv/SetPen "{r: 255, g: 0, b: 0, width: 3, 'off': 0}"

# 3. Tracer les 5 branches : rotation de -144° puis avance de 7.6085
for i in 1 2 3 4 5; do
  echo "Branche $i"
  ros2 service call /turtle1/teleport_relative turtlesim/srv/TeleportRelative "{linear: 7.6085, angular: -2.5133}"
done
```

Réponses aux questions :

**Question 10.** j'ai choisi de dessiner une étoile à 5 branches (pentagramme) de rayon R = 4. Son centre est en (5,544 ; 5,16), un peu sous le milieu de la fenêtre (5,544 ; 5,544) : une étoile monte plus haut au-dessus de son centre (4) qu'elle ne descend en dessous (3,24), et ce décalage la centre visuellement. Le sommet est donc en y = 5,16 + 4 = 9,16. Les services `set_pen` et `teleport_absolute` lèvent le crayon et placent la tortue au sommet sans tracer. Ensuite, la boucle `for` appelle 5 fois `teleport_relative` : la tortue tourne de -144° (`angular: -2.5133`) puis avance d'une branche (`linear: 7.6085`, soit 2 × R × sin 72°). Après 5 branches, elle revient à son point de départ.



Capture :

![Capture étape 1](images/etape1_etoile.png)

## Remarques, difficultés
