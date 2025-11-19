class FactorySchema:

    # ============ Station 1 ============
    # ENTRANCE BELT

    OPC_START_BUTTON = ("OPC_StartButton_S", False)
    OPC_STOP_BUTTON = ("OPC_StopButton_S", True)
    START_BUTTON_0_LIGHT = ("OPC_StartButtonLight_A", False)
    STOP_BUTTON_0_LIGHT = ("OPC_StopButtonLight_A", False)

    OPC_ROLLER_CONVEYOR_4M0 = ("OPC_Belt1_A", False)
    OPC_VISION_SENSOR_1 = ("OPC_VisionSensor1_S", False)

    # MACHINE
    OPC_MACHINE_IS_BUSY = ("OPC_MachineIsBusy_S", False)
    OPC_MACHINE_START_BUTTON = ("OPC_MachineStartButton_A", False)
    OPC_BELT_2 = ("OPC_Belt2_A", False)
    OPC_WRITE_TO_EXIT_BELT_SENSOR = ("OPC_BeltSensor2_S", False)

    # ============ Station 2 ============
    # INSPECTION SENSORS
    OPC_BLUE_BASE_CAMERA_SENSOR = ("OPC_BlueCamera_S", False)
    OPC_GREEN_BASE_CAMERA_SENSOR = ("OPC_GreenCamera_S", False)

    OPC_SORTER_1_FORWARD_AND_POWERED_ACTUATOR = ("OPC_Sorter1Power_A", True)
    OPC_SORTER_1_GREEN_LID_ACTUATOR = ("OPC_Sorter1GreenLid_A", False)
    OPC_SORTER_1_BLUE_LID_ACTUATOR = ("OPC_Sorter1BlueLid_A", False)

    OPC_GREEN_LID_BELT_1 = ("OPC_GreenLidBelt1_A", False)
    OPC_GREEN_LID_BELT_2 = ("OPC_GreenLidBelt2_A", False)
    OPC_BLUE_LID_BELT_1 = ("OPC_BlueLidBelt1_A", False)  
    OPC_BLUE_LID_BELT_2 = ("OPC_BlueLidBelt2_A", False)  

    # ============ Station 3 and 4 ============
    # BLUE CART HANDLER
    OPC_BLUE_LID_POSITIONED_SENSOR = ("OPC_BlueLidPositioned_S", False)
    OPC_BLUE_LID_GRAB_ACTUATOR = ("OPC_BlueLidGrab_A", False)
    OPC_BLUE_LID_POSITIONED_CLAMP = ("OPC_BlueLidPositionedClamp_A", False)
    OPC_BLUE_LID_SENSOR_CLAMP = ("OPC_BlueLidPositionedClamp_S", False)
    
    OPC_BLUE_X_SET_POINT = ("OPC_BlueXSetPoint_A", 0.0) # Set position
    OPC_BLUE_LID_X_MOVING_SENSOR = ("OPC_BlueLidXMoving_S", False) # Is moving

    OPC_BLUE_Z_SET_POINT = ("OPC_BlueZSetPoint_A", 0.0) # Set position
    OPC_BLUE_LID_Z_MOVING_SENSOR = ("OPC_BlueLidZMoving_S", False) # Is moving
    
    OPC_BLUE_LID_ROLLER_1 = ("OPC_BlueLidRoller1", False)

    # GREEN CART HANDLER
    OPC_GREEN_LID_POSITIONED_SENSOR = ("OPC_GreenLidPositioned_S", False)
    OPC_GREEN_LID_GRAB_ACTUATOR = ("OPC_GreenLidGrab_A", False)
    OPC_GREEN_LID_POSITIONED_CLAMP = ("OPC_GreenLidPositionedClamp_A", False)
    OPC_GREEN_LID_SENSOR_CLAMP = ("OPC_GreenLidPositionedClamp_S", False)

    OPC_GREEN_X_SET_POINT = ("OPC_GreenXSetPoint_A", 0.0) # Set position
    OPC_GREEN_LID_X_MOVING_SENSOR = ("OPC_GreenLidXMoving_S", False) # Is moving

    OPC_GREEN_Z_SET_POINT = ("OPC_GreenZSetPoint_A", 0.0) # Set position
    OPC_GREEN_LID_Z_MOVING_SENSOR = ("OPC_GreenLidZMoving_S", False) # Is moving

    OPC_GREEN_LID_ROLLER_1 = ("OPC_GreenLidRoller1_A", False)
    

    # ============ Configuration ============
    # Factory IO Configuration
    FACTORYIO_RESET_ACT = ("FactoryIO_ResetAct", False)
    FACTORYIO_RUN = ("FactoryIO_Run", False)

    OPC_REMOVE_BLUE_EMITTER = ("OPC_RemoveBlueEmitter_A", False)
    OPC_REMOVE_GREEN_EMITTER = ("OPC_RemoveGreenEmitter_A", False)
    OPC_ENTRANCE_EMITER = ("OPC_EntranceEmitter_A", False)

    OPC_EMERGENCY_BUTTON = ("OPC_EmergencyButton_A", False)
    OPC_RESET_BUTTON = ("OPC_ResetButton_A", False)
    OPC_MACHINE_STOP_BUTTON = ("OPC_MachineStopButton_A", False)




