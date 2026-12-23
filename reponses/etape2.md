# Étape 2 — Publish / subscribe · Tuto 07

Pour chaque palier atteint : les commandes utilisées, vos réponses aux questions de l'énoncé et une capture si elle est demandée. Laissez vides les paliers que vous n'avez pas faits.

## 🥉 Bronze — package et nœud bavard

Commandes utilisées :

```bash
cd ~/tp-ros2/src
ros2 pkg create mon_package --build-type ament_python --dependencies rclpy std_msgs --license Apache-2.0
ls ~/tp-ros2/src/mon_package
ls ~/tp-ros2/src/mon_package/mon_package
nano ~/tp-ros2/src/mon_package/mon_package/bavard.py
python3 -m py_compile ~/tp-ros2/src/mon_package/mon_package/bavard.py && echo "Syntaxe OK"
nano ~/tp-ros2/src/mon_package/setup.py
grep -n "bavard" ~/tp-ros2/src/mon_package/setup.py
cd ~/tp-ros2
colcon build --symlink-install
source install/setup.bash
ros2 pkg executables mon_package
ros2 run mon_package bavard
ros2 node list
ros2 topic list
ros2 topic echo /chatter
ros2 topic hz /chatter
ros2 topic info /chatter
ros2 run demo_nodes_py listener
rqt_graph
```

Réponses aux questions :

**Question 1.** Dans `package.xml`, les deux dépendances sont déclarées par deux balises `<depend>` : `<depend>rclpy</depend>` à la ligne 10 et `<depend>std_msgs</depend>` à la ligne 11. Ces lignes ont été générées par l'option `--dependencies rclpy std_msgs` de `ros2 pkg create`.

**Question 2.** Il faut ajouter une ligne dans la liste `console_scripts` de `entry_points`, dans `setup.py` :

```python
'ecouteur = mon_package.ecouteur:main',
```

Elle se lit : l'exécutable `ecouteur` lance la fonction `main` du fichier `ecouteur.py` du module `mon_package`. Il faut ensuite recompiler (`colcon build --symlink-install`) et sourcer (`source install/setup.bash`), car un nouvel exécutable a été ajouté.

**Question 3.**

![Graphe rqt_graph de bavard et listener](images/etape2_graphe.png)

*Figure 1 : graphe `rqt_graph` avec `/bavard` qui publie sur `/chatter` et `/listener` qui s'y abonne.*

Le graphe a la même structure que celui de turtlesim : un nœud qui publie, un topic, un nœud qui s'abonne. Dans turtlesim, `/teleop_turtle` publiait sur `/turtle1/cmd_vel` (type `Twist`) et `/turtlesim` s'y abonnait. Ici, `/bavard` publie sur `/chatter` (type `String`) et `/listener` s'y abonne. La différence est que le publisher est mon propre nœud. Le graphe est aussi plus simple : un seul topic et deux nœuds.

**Question 4.** Le `listener` reçoit mes messages parce qu'il est abonné au même topic que celui sur lequel `bavard` publie. ROS 2 relie automatiquement les publishers et les abonnés qui partagent un topic : les deux nœuds ne se connaissent pas et n'ont pas besoin du code de l'autre. Pour que cela fonctionne, trois éléments doivent être identiques :

- le nom du topic : `chatter` ;
- le type de message : `std_msgs/msg/String` ;
- le `ROS_DOMAIN_ID` des deux terminaux, pour qu'ils se voient sur le réseau.

## 🥈 Argent — nœud ecouteur et modifications

Commandes utilisées :

```bash
# Étape 6 : modifier bavard.py (texte, fréquence, topic, parenthèses), puis relancer à chaque fois
nano ~/tp-ros2/src/mon_package/mon_package/bavard.py
ros2 run mon_package bavard
ros2 topic echo /chatter
ros2 topic hz /chatter
ros2 run demo_nodes_py listener
ros2 topic echo /bavardage
ros2 topic hz /bavardage
ros2 topic info /bavardage
ros2 topic info /chatter

# Étape 7 : le nœud abonné
nano ~/tp-ros2/src/mon_package/mon_package/ecouteur.py
nano ~/tp-ros2/src/mon_package/setup.py
cd ~/tp-ros2
colcon build --symlink-install
source install/setup.bash
ros2 run mon_package bavard
ros2 run mon_package ecouteur
ros2 run mon_package ecouteur --ros-args -r __node:=ecouteur2
ros2 node list
```

Réponses aux questions :

**Question 5.** Avec `--symlink-install`, `colcon` ne copie pas mes fichiers Python dans `install/` : il y crée des liens vers les fichiers de `src/`. Quand je modifie le texte, la fréquence, le nom du topic ou le code du timer dans `bavard.py`, le fichier lu au lancement est donc déjà la nouvelle version. Il suffit d'arrêter le nœud (Ctrl+C) et de le relancer, car Python relit le fichier à chaque démarrage. Une recompilation n'est nécessaire que si je change la structure du package : ajout d'un exécutable dans `setup.py`, modification de `package.xml` ou ajout de fichiers launch ou de configuration.

**Question 6.** Après le passage à `"bavardage"`, ces commandes montrent que `bavard` publie toujours :

```bash
ros2 topic list                 # /bavardage apparaît
ros2 topic echo /bavardage      # "Bonjour ROS 2" défile
ros2 topic hz /bavardage        # environ 2 Hz
ros2 topic info /bavardage      # Publisher count: 1, Subscription count: 0
```

Le `listener` ne reçoit plus rien parce qu'il est abonné au topic `chatter`, alors que `bavard` publie maintenant sur `bavardage`. Pour ROS 2, ce sont deux topics différents, donc rien ne les relie. `ros2 topic info /chatter` affiche d'ailleurs `Publisher count: 0` et `Subscription count: 1`.

**Question 7.** Le message d'erreur obtenu avec `self.create_timer(0.5, self.publier())` :

```text
TypeError: 'NoneType' object is not callable
```

Avec les parenthèses, `self.publier()` est exécutée immédiatement, au moment de la création du timer. Le message est publié une seule fois, puis la fonction renvoie `None`, car elle ne retourne rien. C'est ce `None` qui est donné à `create_timer` à la place de la fonction. À la première échéance du timer, ROS 2 essaie d'appeler `None` comme une fonction, d'où l'erreur, et le nœud s'arrête. Sans parenthèses (`self.publier`), on donne la fonction elle-même, que ROS 2 appelle ensuite toutes les 0,5 s.

**Question 8.** Avec deux `ecouteur` lancés dans deux terminaux, les deux reçoivent chaque message de `bavard` : ROS 2 envoie une copie à chaque abonné du topic. `ros2 node list` affiche alors `/ecouteur` deux fois, avec un avertissement indiquant que des nœuds du graphe portent exactement le même nom. C'est gênant parce qu'un nom de nœud doit être unique : on ne peut plus distinguer les deux nœuds, et les commandes qui visent un nœud par son nom (`ros2 node info /ecouteur`, `ros2 param set /ecouteur …`) sont ambiguës. Avec `ros2 run mon_package ecouteur --ros-args -r __node:=ecouteur2`, le second nœud est renommé : `ros2 node list` affiche `/bavard`, `/ecouteur` et `/ecouteur2`, et les logs du second affichent `[ecouteur2]`.

**Question 9.** Si je lance `ecouteur` avant `bavard`, il n'y a pas d'erreur : l'`ecouteur` attend et n'affiche rien, car aucun message n'est publié. Dès que `bavard` démarre, ROS 2 découvre automatiquement le publisher et les messages arrivent. Si j'arrête `bavard` puis que je le relance, l'`ecouteur` n'affiche plus rien pendant l'arrêt, puis reçoit de nouveau les messages après le redémarrage, sans qu'il soit nécessaire de le relancer. Les deux nœuds ne dépendent pas l'un de l'autre : seul le topic les relie.

## 🥇 Or — communication avec un voisin ou paramètre ROS

Commandes utilisées :

```bash
nano ~/tp-ros2/src/mon_package/mon_package/bavard.py
python3 -m py_compile ~/tp-ros2/src/mon_package/mon_package/bavard.py && echo "Syntaxe OK"
ros2 run mon_package bavard --ros-args -p texte:="Salut"
ros2 run mon_package ecouteur
ros2 param list /bavard
ros2 param get /bavard texte
ros2 param set /bavard texte "Coucou"
```

Réponses aux questions :

**Question 10.** J'ai choisi le défi A : rendre le texte de `bavard` réglable par un paramètre ROS. Dans `bavard.py`, j'ai ajouté deux lignes :

```python
self.declare_parameter("texte", "Bonjour ROS 2")                  # dans __init__
mon_message.data = self.get_parameter("texte").value              # dans publier
```

`declare_parameter` crée le paramètre `texte` avec « Bonjour ROS 2 » comme valeur par défaut. `get_parameter("texte").value` est dans `publier`, donc la valeur est relue à chaque appel du timer, toutes les 0,5 s. Si elle était lue dans `__init__`, elle ne serait lue qu'une fois au démarrage.

Au lancement, `--ros-args -p texte:="Salut"` fixe la valeur initiale. `ros2 param list /bavard` affiche le paramètre `texte` (ainsi que `use_sim_time` et `start_type_description_service`, ajoutés automatiquement par ROS 2). `ros2 param get /bavard texte` renvoie `String value is: Salut`.

Pendant l'exécution, `ros2 param set /bavard texte "Coucou"` répond `Set parameter successful`. Le nœud `ecouteur` passe alors de `Reçu : Salut` à `Reçu : Coucou` **sans que `bavard` soit relancé** : seule la valeur du paramètre a changé. Je n'ai pas eu besoin de recompiler, car j'ai modifié un fichier `.py` existant (`--symlink-install`).

![Défi A : changement du texte avec ros2 param set](images/etape2_defi.png)

*Figure 2 : `ecouteur` passe de « Salut » à « Coucou » après `ros2 param set /bavard texte "Coucou"`, sans relancer `bavard`.*

## Remarques, difficultés

- `colcon build` a échoué avec `IndentationError` : le bloc `entry_points` avait été collé à la place de tout le `setup.py`. J'ai restauré un `setup.py` complet. `Package 'mon_package' not found` n'était qu'une conséquence de cette compilation échouée.
- Une parenthèse oubliée dans `declare_parameter`, puis une ligne collée dans `def publier(...)`, ont causé des `SyntaxError`. `python3 -m py_compile` m'a aidé à trouver la ligne fautive.
- `ros2 run mon_package ecouteur` répondait `No executable found` : il fallait déclarer l'exécutable dans `setup.py`, puis recompiler et sourcer.
- À l'arrêt avec Ctrl+C, les nœuds affichaient une longue erreur `KeyboardInterrupt`. Dans `main`, un `try` / `except` l'intercepte maintenant et le nœud s'arrête proprement.
