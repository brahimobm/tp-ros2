from setuptools import find_packages, setup

package_name = 'mon_package'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='hp',
    maintainer_email='brahim.obm03@gmail.com',
    description='Mon premier package ROS 2',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'bavard = mon_package.bavard:main',
            'ecouteur = mon_package.ecouteur:main',
        ],
    },
)
