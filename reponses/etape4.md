# Étape 4 — Planifier avec MoveIt · Tutos 09, 10 et 11

Pour chaque palier atteint : les commandes utilisées, vos réponses aux questions de l'énoncé et une capture si elle est demandée. Laissez vides les paliers que vous n'avez pas faits.

Les questions des Tutos 09, 10 et 11 ont les mêmes numéros : je les note **T09-Q1**, **T10-Q1**, etc.

## 🥉 Bronze — planification dans RViz, sequence.py

Commandes utilisées :

```bash
# Tuto 09 : démonstration du Panda
ros2 launch moveit_resources_panda_moveit_config demo.launch.py
ros2 node list
ros2 control list_controllers
ros2 topic echo /joint_states --once
rqt_graph

# Tuto 10 : MoveItPy
cd ~/tp-ros2 && source install/setup.bash
cat ~/tp-ros2/src/tp_moveit_py/launch/moveit_py.launch.py
ros2 launch tp_moveit_py moveit_py.launch.py script:=sequence
```

### Tuto 09 — MoveIt dans RViz

**T09-Q1.** Dans le **SRDF** (*Semantic Robot Description Format*), ici `config/panda.srdf` du package `moveit_resources_panda_moveit_config`. Les balises `<group>` définissent `panda_arm` et `hand`, les balises `<group_state>` définissent `ready`, `extended`, `open` et `close`. L'URDF décrit la géométrie et les articulations ; le SRDF ajoute ce dont MoveIt a besoin pour planifier.

**T09-Q2.** Cela dépend de la scène. J'ai cliqué plusieurs fois sur **Plan** dans les deux cas :

| Situation | Trajectoires obtenues |
| --- | --- |
| `ready` → `extended`, sans obstacle | Pratiquement identiques : 5 plans de 11,53 s |
| Même essai avec un mur à contourner | Toutes différentes : de 8,1 s à 12,4 s |

Le planificateur (OMPL, RRTConnect) tire des positions **au hasard** et les relie jusqu'à trouver un chemin sans collision. Sans obstacle, la liaison directe entre le départ et le but fonctionne du premier coup : le hasard n'intervient presque pas. Avec un mur, il faut passer par des positions intermédiaires tirées au hasard, donc le chemin change à chaque fois. MoveIt cherche **un** chemin valide, pas le meilleur.

**T09-Q3.** Le calcul de **cinématique inverse** (*inverse kinematics*, IK) : à partir de la position et de l'orientation voulues pour la pince, trouver les angles des articulations. Le calcul dans l'autre sens, des angles vers la position de la pince, est la cinématique directe. Le Panda a 7 articulations pour 6 degrés de liberté (3 de position, 3 d'orientation) : il y a donc en général une infinité de solutions, et MoveIt en choisit une.

**T09-Q4.**

![Plan qui contourne le mur](images/etape4_obstacle.png)

*Figure 1 : mur de 50 × 5 × 70 cm. Le robot blanc est à la position actuelle, le robot orange est le but de l'autre côté, et le robot transparent montre le plan : le bras se replie et passe au-dessus du mur.*

Quand le but est **dans** le mur, le robot orange devient rouge et la planification échoue.

**T09-Q5.** Non, la boîte n'existe pas physiquement : aucun simulateur ne la connaît. MoveIt la mémorise dans la **scène de planification** (*planning scene*), tenue par le nœud `move_group`. RViz ne fait que l'envoyer et l'afficher. Tous les plans calculés par `move_group` en tiennent compte, quel que soit le programme qui les demande. En revanche, les contrôleurs de ros2_control ne la connaissent pas : si on leur envoyait directement une trajectoire, ils traverseraient la boîte.

**T09-Q6.**

| Contrôleur | Rôle |
| --- | --- |
| `panda_arm_controller` | Fait suivre au bras (7 articulations) la trajectoire calculée par MoveIt |
| `panda_hand_controller` | Ouvre et ferme la pince |
| `joint_state_broadcaster` | Ne commande rien : il lit l'état des articulations et le publie |

C'est `joint_state_broadcaster` qui publie `/joint_states`.

![Graphe rqt_graph de la démonstration](images/etape4_graphe.png)

*Graphe de la démonstration : `/joint_state_broadcaster` publie `/joint_states`, et MoveIt échange avec les deux contrôleurs par des actions (`follow_joint_trajectory` pour le bras, `gripper_cmd` pour la pince).*

**T09-Q7.** C'est ros2_control avec un **matériel simulé** (`mock_components/GenericSystem`) : il recopie les consignes comme si elles étaient aussitôt atteintes, sans calculer de physique. Pour piloter un vrai Panda, il faudrait remplacer ce composant par l'interface matérielle du robot (celle fournie par le fabricant, Franka), dans la description ros2_control. MoveIt, les contrôleurs et RViz resteraient en grande partie les mêmes, avec des vitesses et des limites de sécurité adaptées.

### Tuto 10 — MoveItPy

**T10-Q1.** MoveIt tourne **dans le processus du script Python**, le nœud `moveit_py`. `MoveItPy(...)` y charge le modèle du robot, la scène de planification et les planificateurs, comme une bibliothèque. Avec la démonstration du Tuto 09, RViz envoyait ses demandes à un nœud séparé, `move_group`.

**T10-Q2.** Le launch donne toute la configuration (URDF, SRDF, cinématique, planificateurs) sous forme de paramètres au nœud nommé `moveit_py`. Dans ROS 2, les paramètres appartiennent à un nœud, repéré par son nom. Si le script crée un nœud avec un autre nom, il risque de ne pas recevoir ces paramètres, et MoveItPy ne peut pas démarrer sans la description du robot.

**T10-Q3.** `main` initialise ROS 2 (`rclpy.init()`) et crée un logger. Elle crée ensuite `panda`, l'objet MoveItPy, et en tire trois choses : le groupe du bras (`arm`), le groupe de la pince (`hand`) et la scène de planification (`scene`). Puis elle fait deux mouvements avec le même schéma : partir de la position actuelle, fixer le but, planifier et exécuter. Le premier but est la pose nommée `ready`. Le second est une pose cartésienne : `panda_link8` à 40 cm devant, 20 cm à gauche et 40 cm de haut, pince vers le bas.

**T10-Q4.** `bavard` et `ecouteur` attendent des événements (un timer, un message) : il faut `spin` pour que ROS 2 appelle leurs fonctions. `sequence.py` est une suite d'actions, chacune attendant la fin de la précédente : planifier, exécuter, recommencer. Un simple enchaînement d'instructions suffit, puis le programme se termine. La communication ROS (réception de `/joint_states`, envoi aux contrôleurs) existe quand même : MoveItPy s'en occupe lui-même en arrière-plan.

**T10-Q5.** Résultats des essais :

| Pose demandée | Résultat |
| --- | --- |
| (0,5 ; 0,0 ; 0,3) | Atteinte |
| (0,3 ; -0,3 ; 0,5) | Atteinte |
| (1,5 ; 0,0 ; 0,4) | `Échec de la planification` |

La troisième pose est à 1,5 m, alors que le bras est nettement plus court : la cinématique inverse n'a aucune solution. En avançant centimètre par centimètre avec y = 0 et z = 0,4 :

| x (m) | Planification |
| --- | --- |
| de 0,60 à 0,78 | réussie (4 essais sur 4) |
| 0,79 et 0,80 | échec (0 sur 4) |

La distance maximale devant le robot, à 40 cm de hauteur, est donc d'environ **0,78 m** pour `panda_link8`, avec la pince **vers le bas**. Cette orientation imposée réduit la portée : le poignet doit rester plié.

## 🥈 Argent — TODO de sequence.py

Commandes utilisées :

```bash
# Pince et ligne droite (Tuto 09) : dans RViz
ros2 launch moveit_resources_panda_moveit_config demo.launch.py

# TODO 3 à 5 (Tuto 10)
code ~/tp-ros2
ros2 launch tp_moveit_py moveit_py.launch.py script:=sequence
```

**T09-Q8.** J'utiliserais une ligne droite pour la **descente** sur l'objet et pour la **remontée** juste après la prise (et de même à la dépose). Près de l'objet, une courbe pourrait le pousser, le renverser ou cogner un doigt. Pour le transport entre les deux, une trajectoire libre convient.

Comparaison pour une descente de 10 cm depuis `ready` :

| Planification | Écart maximal à la ligne droite |
| --- | --- |
| Normale | 3 mm |
| **Use Cartesian Path** | 0,0 mm |

L'écart est petit sur 10 cm, mais il compte quand les doigts passent à 1 ou 2 cm de l'objet.

**T10-Q6.** La planification échoue : `Échec de la planification`, et le bras passe à la suite. Dans la position demandée, la pince serait à l'intérieur de la boîte. MoveIt vérifie que le but est sans collision avant de chercher un chemin : ici, aucun état valable n'existe. En retirant la boîte, la même pose est atteinte.

**T10-Q7.**

![Le bras contourne le mur](images/etape4_moveitpy.png)

*Figure 2 : passage de y = -0,3 à y = 0,3. Le robot transparent est la trajectoire planifiée, au-dessus du mur.*

Ma partie de `main` (TODO 3 à 5) :

```python
    # 3. Ouvrir puis fermer la pince
    for etat in ["open", "close"]:
        hand.set_start_state_to_current_state()
        hand.set_goal_state(configuration_name=etat)
        plan_and_execute(panda, hand, logger)

    # 4. Ajouter le mur. Le bras repasse d'abord par « ready » : en (0.4, 0.2, 0.4), la pince
    #    toucherait le mur et MoveIt refuserait de planifier (état de départ en collision).
    arm.set_start_state_to_current_state()
    arm.set_goal_state(configuration_name="ready")
    plan_and_execute(panda, arm, logger)
    ajouter_boite(scene, "mur", (0.45, 0.0, 0.25), (0.05, 0.4, 0.5))

    # 5. Trois poses, d'un côté puis de l'autre du mur
    for y in [0.3, -0.3, 0.3]:
        arm.set_start_state_to_current_state()
        arm.set_goal_state(pose_stamped_msg=pose_pince_vers_le_bas(0.45, y, 0.3), pose_link="panda_link8")
        if plan_and_execute(panda, arm, logger, essais=10):
            logger.info(f"Pose atteinte : y = {y}")
```

J'ai aussi ajouté à `plan_and_execute` le paramètre `essais` : voir les remarques.

## 🥇 Or — prise et dépose, ou Gazebo

J'ai fait les deux : la prise et dépose simulée (`prise.py`), puis le défi Gazebo (Tuto 11).

### Prise et dépose (Tuto 10)

Commandes utilisées :

```bash
cd ~/tp-ros2/src/tp_moveit_py
nano tp_moveit_py/prise.py
nano setup.py                        # 'prise = tp_moveit_py.prise:main'
cd ~/tp-ros2
colcon build --symlink-install
source install/setup.bash
ros2 launch tp_moveit_py moveit_py.launch.py script:=prise
```

**T10-Q8.** La séquence :

1. bras en `ready`, puis ajout de la table et du cube de 4 cm ;
2. pince ouverte, approche 15 cm au-dessus de la position de prise ;
3. descente en ligne droite, cube **attaché** à la pince, doigts fermés à 4 cm, remontée en ligne droite ;
4. transport de y = 0,2 à y = -0,2, descente, ouverture, cube **détaché**, remontée ;
5. retour en `ready`.

![Le cube transporté par la pince](images/etape4_prise.png)

*Figure 3 : le cube attaché (violet) au-dessus de la zone de dépose.*

Les difficultés et les solutions :

| Difficulté | Solution |
| --- | --- |
| La pince est montée à 45° sur la bride : avec `pose_pince_vers_le_bas`, les doigts arrivent en diagonale sur le cube | Tourner la pose de -45° autour de la verticale |
| Descendre en ligne droite | Planificateur Pilz `LIN`, avec les paramètres `pilz_lin` de `moveit_py.yaml` |
| `LIN` refusé : l'accélération de `panda_joint2` dépasse sa limite avec un facteur de 0,5 | Passer les facteurs de vitesse et d'accélération à 0,2 |
| Le cube posé exactement sur la table compte comme une collision | Laisser 2 mm entre les deux |
| Fermer la pince sur le cube est une collision | Attacher le cube **avant** de fermer, en autorisant la main et les doigts à le toucher (`touch_links`) |
| De temps en temps, le cube attaché était décalé : MoveIt calculait sa place avec une ancienne position du bras | Donner directement sa position dans le repère de la pince (`panda_hand`) |

Une fois attaché, le cube suit le bras et MoveIt en tient compte. Pour le vérifier : une descente trop basse, où seul le cube toucherait la table, est refusée avec le cube et acceptée sans.

### Défi Gazebo (Tuto 11)

Commandes utilisées :

```bash
# Étape 1 : Gazebo seul
gz sim shapes.sdf

# Étapes 2 à 4 : robot à roues
ros2 launch gz_ros2_control_demos diff_drive_example.launch.py
ros2 run gz_ros2_control_demos example_diff_drive --ros-args -p use_sim_time:=true   # voir les remarques
ros2 control list_controllers
ros2 node list
ros2 topic list
rqt_graph
ros2 topic info /diff_drive_base_controller/cmd_vel
ros2 topic pub --rate 10 /diff_drive_base_controller/cmd_vel geometry_msgs/msg/TwistStamped \
  "{twist: {linear: {x: 0.5}, angular: {z: 0.5}}}"

# Étape 5 : chariot
ros2 launch gz_ros2_control_demos cart_example_position.launch.py
ros2 run gz_ros2_control_demos example_position
```

**T11-Q1.** La forme tombe, de plus en plus vite, puis s'arrête sur le sol. Par exemple, le cube placé à 3 m retombe jusqu'à 0,5 m : c'est la hauteur de son centre quand il est posé, car il mesure 1 m. Ce comportement est impossible dans RViz : RViz affiche seulement les positions qu'on lui publie, sans masse, ni gravité, ni contact. Gazebo, lui, **calcule** le mouvement à chaque pas de temps.

**T11-Q2.** C'est `joint_state_broadcaster` qui est présent dans les deux cas. Il lit l'état des articulations et le publie sur `/joint_states` : RViz et `robot_state_publisher` en ont besoin quel que soit le robot. Il ne commande rien. L'autre contrôleur dépend du robot : `diff_drive_base_controller` pour les roues, `panda_arm_controller` et `panda_hand_controller` pour le Panda.

**T11-Q3.** `/clock` donne l'heure **simulée**. Le temps du simulateur n'avance pas comme le temps réel : il s'arrête quand on met en pause, et il ralentit si le calcul est trop lourd (environ 70 % de la vitesse réelle pendant mes essais). Les nœuds réglés avec `use_sim_time` suivent cette horloge. Sans elle, les vitesses, les délais et les dates des messages seraient faux par rapport à la simulation.

**T11-Q4.**

![Robot à roues dans Gazebo](images/etape4_gazebo.png)

*Figure 4 : le robot à deux roues motrices tourne en rond dans Gazebo.*

**T11-Q5.**

| | Tortue (étape 1) | Robot à roues |
| --- | --- | --- |
| Topic | `/turtle1/cmd_vel` | `/diff_drive_base_controller/cmd_vel` |
| Type | `Twist` | `TwistStamped` (un `Twist` avec une date) |
| Qui reçoit la commande | Le simulateur directement | Un contrôleur de ros2_control |
| Mouvement | Vitesse appliquée aussitôt | Accélération limitée, masse, contact des roues avec le sol |

C'est le contrôleur `diff_drive_base_controller` qui calcule la vitesse de chaque roue, à partir de l'écartement des roues (L = 1,25 m) et de leur rayon (r = 0,3 m) :

- roue gauche : (v - ω × L / 2) / r = (0,5 - 0,3125) / 0,3 = 0,63 rad/s ;
- roue droite : (v + ω × L / 2) / r = (0,5 + 0,3125) / 0,3 = 2,71 rad/s.

`/joint_states` donne bien 0,62 et 2,71 rad/s. La roue droite tourne plus vite, donc le robot tourne à gauche.

**T11-Q6.** Le contrôleur a un délai de sécurité, `cmd_vel_timeout: 0.5` : s'il ne reçoit plus de commande pendant 0,5 s, il remet la vitesse à zéro. Avec la limite d'accélération, le robot est à l'arrêt environ une seconde après la dernière commande. Sur un vrai robot, c'est indispensable : si le programme plante ou si le réseau est coupé, le robot s'arrête au lieu de continuer sur sa lancée.

**T11-Q7.** On commande en **vitesse** ce qui doit se déplacer librement, sans position finale précise : des roues, un convoyeur. On commande en **position** ce qui doit atteindre un endroit précis et y rester : une articulation de bras, un axe sur rail, une pince. Ici, le chariot va successivement en 0, -1, 1 puis 0 m.

Le contrôleur du bras Panda reçoit de MoveIt une **trajectoire** : une suite de positions des 7 articulations, chacune avec une date (et des vitesses). Il calcule les positions intermédiaires et les envoie au matériel comme consignes de **position**. C'est le même type de contrôleur que pour le chariot : `JointTrajectoryController`, avec la même action `follow_joint_trajectory`.

## Remarques, difficultés

- **Mur ajouté au mauvais moment.** Si le mur est ajouté alors que le bras est en (0,4 ; 0,2 ; 0,4), la pince est déjà dedans. MoveIt refuse alors tout mouvement (`CheckStartStateCollision failed`). Solution : revenir en `ready` avant d'ajouter le mur.
- **Plans rejetés près du mur.** Environ un plan sur deux était refusé avec `Computed path is not valid` : le chemin frôlait un coin du mur, et la vérification finale le détectait. Le planificateur étant aléatoire, il suffit de redemander un plan : c'est le rôle du paramètre `essais` (1 par défaut, 10 autour du mur). Des lignes `[ERROR]` de MoveIt peuvent donc apparaître alors que le mouvement réussit ensuite.
- **RViz n'affichait ni le mur ni les mouvements.** MoveItPy publie la scène sur `/monitored_planning_scene`, mais la configuration fournie écoutait `/moveit_cpp/monitored_planning_scene`. J'ai corrigé *Planning Scene Topic* dans `config/panda_moveit_py.rviz`.
- **Le robot à roues ne s'arrêtait pas.** Après **Ctrl+C** sur `example_diff_drive`, il continuait à rouler. Ce programme date ses messages avec l'heure réelle, alors que le contrôleur utilise l'heure simulée : la dernière commande semble venir du futur et ne devient jamais trop ancienne. Avec `--ros-args -p use_sim_time:=true`, il s'arrête normalement. Avec `ros2 topic pub`, le problème n'existe pas : la date est vide et le contrôleur la remplace par la sienne.
