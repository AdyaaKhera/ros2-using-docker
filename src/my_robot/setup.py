from setuptools import find_packages, setup

package_name = 'my_robot'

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
    maintainer='root',
    maintainer_email='root@todo.todo',
    description='TODO: Package description',
    license='MIT',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'counter = my_robot.counter:main',
            'listener = my_robot.my_listener:main',
            'robot_sim = my_robot.robot_sim:main',
            'follower = my_robot.follower:main',
            'mujoco_sim = my_robot.mujoco_sim:main',
            'camera = my_robot.camera:main',
        ],
    },
)
