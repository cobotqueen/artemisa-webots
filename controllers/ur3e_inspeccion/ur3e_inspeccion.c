/*
 * ARTEMISA - Poses de inspeccion del UR3e montado sobre el MiR200.
 *
 *   1 : transporte (brazo recogido, para circular)
 *   2 : inspeccion al frente
 *   3 : inspeccion a la izquierda
 *   4 : inspeccion a la derecha
 *   5 : inspeccion al frente, alta
 *   6 : inspeccion al frente, baja
 *
 * Los angulos estan en radianes y en el mismo orden que en PolyScope:
 * base, hombro, codo, muneca 1, muneca 2, muneca 3.
 * La camara "camara_rgb" va en la brida de la herramienta. En todas las poses mira en horizontal y queda derecha.
 * Las alturas de camara de los comentarios estan medidas en la simulacion, respecto al suelo.
 *
 * Las poses se piden con las teclas 1 a 6 (Webots de escritorio) o desde el panel de botones del
 * MiR200, que se las manda por radio (dispositivos Emitter/Receiver "radio", canal 1).
 *
 * Con el argumento "demo" recorre las poses sola, una cada 4 segundos.
 */

#include <stdio.h>
#include <string.h>
#include <webots/camera.h>
#include <webots/keyboard.h>
#include <webots/motor.h>
#include <webots/receiver.h>
#include <webots/robot.h>

#define N_EJES 6
#define N_POSES 6
#define VELOCIDAD 1.0 /* rad/s, igual para todos los ejes */

static const char *EJES[N_EJES] = {"shoulder_pan_joint", "shoulder_lift_joint", "elbow_joint",
                                   "wrist_1_joint",      "wrist_2_joint",       "wrist_3_joint"};

static const char *NOMBRES[N_POSES] = {"transporte",              "inspeccion al frente",       "inspeccion a la izquierda",
                                       "inspeccion a la derecha", "inspeccion al frente, alta", "inspeccion al frente, baja"};

static const double POSES[N_POSES][N_EJES] = {
  {0.0, -2.60, 2.50, 0.10, 1.57, 3.14},   /* 1 transporte: camara a 0,96 m mirando al frente          */
  {0.0, -1.40, 1.60, -0.20, 1.57, 3.14},  /* 2 frente: camara a 1,02 m, 12 cm por delante del MiR      */
  {1.57, -1.40, 1.60, -0.20, 1.57, 3.14}, /* 3 izquierda: camara a 1,02 m, 11 cm por fuera del lateral */
  {-1.57, -1.40, 1.60, -0.20, 1.57, 3.14},/* 4 derecha                                                 */
  {0.0, -1.57, 0.30, 1.27, 1.57, 3.14},   /* 5 frente alta: camara a 1,26 m                            */
  {0.0, -1.00, 1.80, -0.80, 1.57, 3.14}}; /* 6 frente baja: camara a 0,87 m                            */

static WbDeviceTag motores[N_EJES];

static void ir_a(int pose) {
  for (int i = 0; i < N_EJES; ++i)
    wb_motor_set_position(motores[i], POSES[pose][i]);
  printf("[UR3e] pose %d: %s\n", pose + 1, NOMBRES[pose]);
}

int main(int argc, char **argv) {
  wb_robot_init();
  const int paso = (int)wb_robot_get_basic_time_step();
  const int demo = argc > 1 && strcmp(argv[1], "demo") == 0;

  for (int i = 0; i < N_EJES; ++i) {
    motores[i] = wb_robot_get_device(EJES[i]);
    wb_motor_set_velocity(motores[i], VELOCIDAD);
  }

  WbDeviceTag camara = wb_robot_get_device("camara_rgb");
  if (camara)
    wb_camera_enable(camara, 2 * paso);

  ir_a(0);

  if (demo) {
    printf("[UR3e] modo demo: recorre las poses sola\n");
    int pose = 0;
    double siguiente = 4.0;
    while (wb_robot_step(paso) != -1) {
      if (wb_robot_get_time() >= siguiente) {
        pose = (pose + 1) % N_POSES;
        ir_a(pose);
        siguiente += 4.0;
      }
    }
    wb_robot_cleanup();
    return 0;
  }

  wb_keyboard_enable(paso);
  WbDeviceTag radio = wb_robot_get_device("radio");
  if (radio)
    wb_receiver_enable(radio, paso);
  printf("[UR3e] Teclas 1 a 6, o botones del panel del MiR200, para cambiar de pose.\n");

  int tecla_anterior = -1;
  while (wb_robot_step(paso) != -1) {
    const int tecla = wb_keyboard_get_key();
    if (tecla != tecla_anterior && tecla >= '1' && tecla < '1' + N_POSES)
      ir_a(tecla - '1');
    tecla_anterior = tecla;

    /* Ordenes que llegan por radio desde el MiR200: un entero con el numero de pose (1 a 6). */
    while (radio && wb_receiver_get_queue_length(radio) > 0) {
      if (wb_receiver_get_data_size(radio) == sizeof(int)) {
        const int pose = *(const int *)wb_receiver_get_data(radio);
        if (pose >= 1 && pose <= N_POSES)
          ir_a(pose - 1);
      }
      wb_receiver_next_packet(radio);
    }
  }

  wb_robot_cleanup();
  return 0;
}
