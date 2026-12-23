# Étape 3 — Décrire et voir un robot · Tuto 08

Pour chaque palier atteint : les commandes utilisées, vos réponses aux questions de l'énoncé et une capture si elle est demandée. Laissez vides les paliers que vous n'avez pas faits.

## 🥉 Bronze — mini-bras dans RViz, repères TF

Commandes utilisées :

```bash
# Étape 1 : le package
cd ~/tp-ros2/src
ros2 pkg create mini_bras --build-type ament_python --license Apache-2.0
mkdir -p mini_bras/urdf mini_bras/launch mini_bras/rviz

# Étapes 2 et 3 : écrire et vérifier l'URDF
nano ~/tp-ros2/src/mini_bras/urdf/mini_bras.urdf
check_urdf ~/tp-ros2/src/mini_bras/urdf/mini_bras.urdf

# Étape 4 : trois terminaux
ros2 run robot_state_publisher robot_state_publisher \
  --ros-args -p robot_description:="$(cat ~/tp-ros2/src/mini_bras/urdf/mini_bras.urdf)"
ros2 run joint_state_publisher_gui joint_state_publisher_gui
rviz2

# Étape 5 : observer
ros2 topic echo /joint_states
ros2 run tf2_ros tf2_echo base bras
cd ~/tp-ros2/reponses/images
ros2 run tf2_tools view_frames
rqt_graph
```

Réponses aux questions :

**Question 1.** Une boîte est toujours dessinée centrée sur son `origin`. La barre mesure 0,4 m : en la décalant de la moitié, 0,2 m, elle va de `x = 0` à `x = 0,4`, et une de ses extrémités est sur l'axe de l'épaule. Avec `x = 0`, la barre serait centrée sur l'épaule : elle dépasserait de 20 cm de chaque côté et tournerait autour de son milieu, comme une hélice. L'articulation ne changerait pas : seule la forme affichée serait décalée.

**Question 2.** Non, l'URDF n'est pas du HTML, c'est du XML. Le point commun est la syntaxe : des balises imbriquées avec des attributs, `<balise attribut="valeur">…</balise>`. La différence est le vocabulaire et l'usage. Le HTML a des balises fixées (`<p>`, `<a>`…) et décrit une page web pour un navigateur. L'URDF a les siennes (`<link>`, `<joint>`…) et décrit un robot pour ROS. Le XML est aussi plus strict : une balise mal fermée donne une erreur, alors qu'un navigateur affiche quand même la page.

**Question 3.**

![RViz avec le bras tourné](images/etape3_rviz.png)

*Figure 1 : le mini-bras dans RViz, curseur `epaule` à 1,019 rad.*

**Question 4.** Non, RViz ne simule rien : il affiche ce qui est publié sur `/robot_description` et `/tf`. Il n'y a ni gravité, ni collision, ni moteur.

- Si j'arrête le terminal 2 (curseurs), plus personne ne publie `/joint_states`, donc `robot_state_publisher` ne met plus à jour le repère `bras`. Le bras reste figé dans sa dernière position. Les axes du repère `bras` deviennent gris, puis finissent par disparaître.
- Si j'arrête ensuite le terminal 1, plus rien n'est publié. Le robot reste pourtant affiché, car RViz garde la description et les dernières positions reçues. En revanche, un RViz lancé à ce moment-là n'aurait aucun robot à afficher.

**Question 5.** `tf2_echo` donne la position de l'**origine** du repère `bras` dans le repère `base`. Cette origine est sur l'axe de l'épaule : quand le bras tourne, elle ne se déplace pas, seule l'orientation change. La valeur 0,3 vient de `<origin xyz="0 0 0.3"/>` dans le joint `epaule`. Par exemple, avec le curseur à 1,019 rad :

```text
- Translation: [0.000, 0.000, 0.300]
- Rotation: in RPY (radian) [0.000, -0.000, 1.019]
- Rotation: in RPY (degree) [0.000, -0.000, 58.388]
```

**Question 6.** C'est `joint_state_publisher_gui` : il fabrique les angles des articulations à partir des curseurs. Un robot réel publierait à sa place, sur le même topic `/joint_states`, les angles **mesurés** par ses capteurs (les codeurs des moteurs). Le reste du montage ne changerait pas.

![Graphe rqt_graph du mini-bras](images/etape3_graphe.png)

*Figure 2 : `/joint_states` relie les curseurs à `/robot_state_publisher`, qui publie `/tf`. Sur ce graphe, le nœud des curseurs s'appelle `/joint_state_publisher`.*

L'arbre des repères produit par `view_frames` (`base` au-dessus de `bras`) : [PDF de view_frames](images/frames_2026-12-23_00.32.32.pdf).

## 🥈 Argent — coude, pince et fichier launch

Commandes utilisées :

```bash
# Étape 6 : coude et pince
nano ~/tp-ros2/src/mini_bras/urdf/mini_bras.urdf
check_urdf ~/tp-ros2/src/mini_bras/urdf/mini_bras.urdf

# Étape 7 : fichier launch
nano ~/tp-ros2/src/mini_bras/launch/mini_bras.launch.py
nano ~/tp-ros2/src/mini_bras/setup.py
nano ~/tp-ros2/src/mini_bras/package.xml
cd ~/tp-ros2
colcon build --symlink-install
source install/setup.bash
ros2 launch mini_bras mini_bras.launch.py
```

Résultat de `check_urdf` :

```text
root Link: base has 1 child(ren)
    child(1):  bras
        child(1):  avant_bras
            child(1):  paume
                child(1):  doigt
```

![Mini-bras complet dans RViz](images/etape3_pince.png)

*Figure 3 : les trois curseurs `epaule`, `coude` et `glissiere`. La paume porte un doigt fixe (gris) ; le doigt mobile (rouge) coulisse de 0 à 3 cm.*

Réponses aux questions :

**Question 7.** L'épaule tourne autour de z, l'axe vertical : le bras balaie un plan horizontal. Le coude doit faire monter et descendre l'avant-bras, donc tourner dans un plan vertical : il faut un axe horizontal, perpendiculaire à la barre. La barre est le long de x, donc l'axe est y. Un angle positif fait descendre l'avant-bras, un angle négatif le fait monter (figure 3 : -0,378 rad).

Le joint de la paume est de type `fixed` : il n'a aucun mouvement possible, donc aucune valeur à régler. Il n'a pas de curseur.

**Question 8.** Pour `bavard.py`, le fichier était déjà accessible depuis `install/` par un lien (`--symlink-install`) : la modification était prise en compte tout de suite. Ici, j'ai ajouté de **nouveaux** fichiers et modifié `data_files` dans `setup.py`. `colcon` ne lit `setup.py` qu'à la compilation : sans recompiler, le launch, l'URDF et la configuration de RViz ne sont pas dans `install/`, là où `get_package_share_directory` les cherche.

Si je modifie maintenant l'URDF, je n'ai pas besoin de recompiler : avec `--symlink-install`, le fichier de `install/` est un lien qui mène à celui de `src/` (visible avec `ls -l install/mini_bras/share/mini_bras/urdf`). Il suffit de relancer le launch. Il faudrait recompiler sans cette option, ou si j'ajoutais un nouveau fichier.

## 🥇 Or — description en xacro

Commandes utilisées :

```bash
nano ~/tp-ros2/src/mini_bras/urdf/mini_bras.urdf.xacro
cd ~/tp-ros2/src/mini_bras
xacro urdf/mini_bras.urdf.xacro > /tmp/mini_bras.urdf && check_urdf /tmp/mini_bras.urdf
nano launch/mini_bras.launch.py      # lire le résultat de xacro au lieu du fichier URDF
cd ~/tp-ros2
colcon build --symlink-install
source install/setup.bash
ros2 launch mini_bras mini_bras.launch.py
```

Réponses aux questions :

**Question 9.** La macro `segment` crée une barre et l'articulation qui la relie à son parent :

```xml
<xacro:macro name="segment"
             params="nom parent articulation longueur axe position butee effort couleur epaisseur:=0.04">
  <link name="${nom}">
    <visual>
      <origin xyz="${longueur/2} 0 0"/>
      <geometry><box size="${longueur} ${epaisseur} ${epaisseur}"/></geometry>
      <material name="${couleur}"/>
    </visual>
  </link>

  <joint name="${articulation}" type="revolute">
    <parent link="${parent}"/>
    <child  link="${nom}"/>
    <origin xyz="${position}" rpy="0 0 0"/>
    <axis   xyz="${axe}"/>
    <limit lower="${-butee}" upper="${butee}" effort="${effort}" velocity="2.2"/>
  </joint>
</xacro:macro>
```

Elle est appelée deux fois, pour le bras et pour l'avant-bras. xacro apporte :

- des **macros** : la structure est écrite une seule fois ;
- des **variables** : `longueur_bras` sert à la forme du bras **et** à la position du coude, donc une seule valeur à changer ;
- des **calculs** : `${longueur/2}` centre la barre automatiquement.

Le résultat de `xacro` est un URDF ordinaire. Comparé à `mini_bras.urdf`, il a les mêmes liens, les mêmes formes et les mêmes articulations.

Le Panda a 7 articulations et une pince : écrit à la main, son URDF serait très long et plein de répétitions. Avec xacro, on peut aussi découper la description en plusieurs fichiers (le bras, la pince, ros2_control) et choisir des options au lancement.

## Remarques, difficultés

- Le fichier xacro se termine par `.urdf.xacro` : la ligne `glob('urdf/*.urdf')` de `setup.py` ne l'installe pas. Je l'ai remplacée par `glob('urdf/*.urdf*')`.
- Dans `package.xml`, il faut ajouter `<exec_depend>xacro</exec_depend>`, car le launch l'utilise.
- `mini_bras.urdf` reste à côté de la version xacro, pour pouvoir refaire les étapes 2 à 6. Le launch utilise la version xacro.
