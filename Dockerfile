# Para ejecutar la simulacion en webots.cloud: parte de la imagen oficial de Webots R2027a,
# copia el proyecto y compila los dos controladores en C.
FROM cyberbotics/webots.cloud:R2027a-ubuntu26.04
ARG PROJECT_PATH
RUN mkdir -p $PROJECT_PATH
COPY . $PROJECT_PATH
RUN cd $PROJECT_PATH/controllers/mir200_teleop && make clean && make
RUN cd $PROJECT_PATH/controllers/ur3e_inspeccion && make clean && make
