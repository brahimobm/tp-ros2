"""Défi de l'étape 4 : prise et dépose simulée d'un cube avec le Panda.

Lancement :
    ros2 launch tp_moveit_py moveit_py.launch.py script:=prise

Le bras prend un cube posé sur une table (à gauche), le transporte et le dépose à droite.
"""

import time

import rclpy
from geometry_msgs.msg import Pose
from rclpy.logging import get_logger
from moveit.core.robot_state import RobotState
from moveit.planning import MoveItPy, PlanRequestParameters
from moveit_msgs.msg import AttachedCollisionObject, CollisionObject
from shape_msgs.msg import SolidPrimitive

from tp_moveit_py.sequence import ajouter_boite, pose_pince_vers_le_bas

# Dimensions en mètres, positions dans le repère panda_link0
COTE_CUBE = 0.04
HAUTEUR_TABLE = 0.10
JEU = 0.002  # le cube est posé 2 mm au-dessus de la table : un contact exact compte comme une collision
PRISE = (0.5, 0.2)
DEPOSE = (0.5, -0.2)

Z_CUBE = HAUTEUR_TABLE + JEU + COTE_CUBE / 2
BRIDE_DOIGTS = 0.103  # distance entre panda_link8 (la bride) et le bout des doigts
Z_BAS = Z_CUBE + BRIDE_DOIGTS
Z_HAUT = Z_BAS + 0.15


class Prise:
    def __init__(self):
        self.logger = get_logger("prise")
        self.panda = MoveItPy(node_name="moveit_py")
        self.arm = self.panda.get_planning_component("panda_arm")
        self.hand = self.panda.get_planning_component("hand")
        self.scene = self.panda.get_planning_scene_monitor()
        # Planificateur Pilz, mouvement LIN : la pince se déplace en ligne droite
        self.ligne_droite = PlanRequestParameters(self.panda, "pilz_lin")
        # À 0.5 (valeur du fichier de configuration), l'accélération de panda_joint2 dépasse sa limite
        self.ligne_droite.max_velocity_scaling_factor = 0.2
        self.ligne_droite.max_acceleration_scaling_factor = 0.2

    def executer(self, composant, nom, parametres=None, essais=10):
        """Planifie (plusieurs essais si besoin) puis exécute. Arrête le programme en cas d'échec."""
        for _ in range(essais):
            if parametres is None:
                plan = composant.plan()
            else:
                plan = composant.plan(single_plan_parameters=parametres)
            if plan:
                self.panda.execute(plan.trajectory, controllers=[])
                time.sleep(0.5)
                self.logger.info(f"[OK] {nom}")
                return
        raise RuntimeError(f"Échec de la planification : {nom}")

    def aller_ready(self):
        self.arm.set_start_state_to_current_state()
        self.arm.set_goal_state(configuration_name="ready")
        self.executer(self.arm, "bras en ready")

    def aller_a(self, x, y, z, nom, droite=False):
        """Amène la bride en (x, y, z), pince vers le bas et doigts alignés avec les faces du cube."""
        pose = pose_pince_vers_le_bas(x, y, z)
        # Rotation de -45° autour de la verticale : la pince est montée à 45° sur la bride
        pose.pose.orientation.x = 0.9239
        pose.pose.orientation.y = -0.3827
        self.arm.set_start_state_to_current_state()
        self.arm.set_goal_state(pose_stamped_msg=pose, pose_link="panda_link8")
        self.executer(self.arm, nom, self.ligne_droite if droite else None)

    def regler_pince(self, ouverture, nom):
        """Règle l'écartement des doigts : ouverture totale, en mètres (0 à 0,07)."""
        but = RobotState(self.panda.get_robot_model())
        but.set_joint_group_positions("hand", [ouverture / 2])
        self.hand.set_start_state_to_current_state()
        self.hand.set_goal_state(robot_state=but)
        self.executer(self.hand, nom)

    def attacher_cube(self):
        """Attache le cube à la pince : il suit le bras et MoveIt en tient compte en planifiant."""
        attache = AttachedCollisionObject()
        attache.link_name = "panda_hand"
        # Liens autorisés à toucher le cube
        attache.touch_links = ["panda_hand", "panda_leftfinger", "panda_rightfinger"]

        # La position est donnée dans le repère de la pince : le cube est entre les doigts.
        # Sans elle, MoveIt la calcule lui-même, parfois avec une position du bras périmée.
        attache.object.header.frame_id = "panda_hand"
        attache.object.id = "cube"
        attache.object.primitives.append(
            SolidPrimitive(type=SolidPrimitive.BOX, dimensions=[COTE_CUBE] * 3))
        pose = Pose()
        pose.position.z = BRIDE_DOIGTS
        pose.orientation.w = 1.0
        attache.object.primitive_poses.append(pose)
        attache.object.operation = CollisionObject.ADD

        with self.scene.read_write() as scene:
            scene.process_attached_collision_object(attache)
            scene.current_state.update()
        self.logger.info("[OK] cube attaché")

    def detacher_cube(self):
        """Détache le cube de la pince et le repose sur la table, dans la zone de dépose."""
        attache = AttachedCollisionObject()
        attache.link_name = "panda_hand"
        attache.object.id = "cube"
        attache.object.operation = CollisionObject.REMOVE
        with self.scene.read_write() as scene:
            scene.process_attached_collision_object(attache)
            scene.current_state.update()
        self.poser_cube(DEPOSE)
        self.logger.info("[OK] cube détaché")

    def poser_cube(self, position):
        ajouter_boite(self.scene, "cube", (*position, Z_CUBE), (COTE_CUBE,) * 3)

    def lancer(self):
        self.aller_ready()

        # 1. La table et le cube
        ajouter_boite(self.scene, "table", (0.5, 0.0, HAUTEUR_TABLE / 2), (0.4, 0.8, HAUTEUR_TABLE))
        self.poser_cube(PRISE)

        # 2. Approche au-dessus du cube, pince ouverte
        self.regler_pince(0.07, "pince ouverte")
        self.aller_a(*PRISE, Z_HAUT, "au-dessus du cube")

        # 3. Descente, prise, remontée
        self.aller_a(*PRISE, Z_BAS, "descente sur le cube", droite=True)
        self.attacher_cube()
        self.regler_pince(COTE_CUBE, "pince fermée sur le cube")
        self.aller_a(*PRISE, Z_HAUT, "remontée avec le cube", droite=True)

        # 4. Transport, dépose, remontée
        self.aller_a(*DEPOSE, Z_HAUT, "au-dessus de la zone de dépose")
        self.aller_a(*DEPOSE, Z_BAS, "descente vers la table", droite=True)
        self.regler_pince(0.07, "pince ouverte, cube lâché")
        self.detacher_cube()
        self.aller_a(*DEPOSE, Z_HAUT, "remontée à vide", droite=True)

        # 5. Retour
        self.aller_ready()
        self.logger.info("Prise et dépose terminées")


def main():
    rclpy.init()
    prise = Prise()
    try:
        prise.lancer()
    except RuntimeError as erreur:
        prise.logger.error(str(erreur))
    rclpy.shutdown()


if __name__ == "__main__":
    main()
