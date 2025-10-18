import serial.tools.list_ports
import time
from utils.navigate_module import GPS_Pak


def getSelfGPS():
    # 获取GPS串口信息
    ports = [port.name for port in serial.tools.list_ports.comports()]  # comx(one) is IMU ; comy(two) is GPS
    # print(ports)

    # 初始化串口
    GPS = serial.Serial(ports[0], 9600)
    dt = 1
    # 判断串口工作状态
    if GPS.isOpen():
        print("GPS Serial Opened! ")
    else:
        print("GPS Serial Open Failed!")

    # GPS冷启动时间 5s
    # time.sleep(1)

    # 初始化经纬度轨迹列表
    gps_lat_origin = []  # 原始数据 纬度
    gps_lon_origin = []  # 原始数据 经度
    gps_lat = []
    gps_lon = []
    v = []  # 速度
    v_direction = []  # 速度方向
    DOP = []  # (PDOP,HDOP,VDOP)
    NMEA = []  # NMEA所有语句，列表嵌套字典
    v_gain = 1.00

    '''
    # 寄存器命令执行函数
    def Run_Command(Command):
        time_off = time.time()
        while True:
            if time.time() - time_off < 0.1:
                GPS.write(Command)
                GPS.write(GPS_Pak.GPS_Save)
                GPS.write(GPS_Pak.GPS_Save)
            else:
                del(time_off)
                break

    # 初始化第一步
    Run_Command(GPS_Pak.GPS_Baud_19200bps)
    time.sleep(5)

    # 初始化第二步
    Run_Command(GPS_Pak.GPS_Rate_Output_10Hz)
    time.sleep(5)
    '''



    time.sleep(dt)

    GPS_Serial_data = GPS.read(GPS.in_waiting)  # 获取GPS电文
    # print(GPS_Serial_data)

    if GPS_Serial_data != '':
        GPS_NMEA_data = GPS_Pak.GPS_Message(Data=GPS_Serial_data)  # 获得NMEA格式电文
        # print(Gps_NMEA_data)

        if GPS_NMEA_data != False:
            GNRMC_data = GPS_Pak.Gnrmc(Data=GPS_NMEA_data)  # 获得GNRMC电文
            # print(GNRMC_data)

            if GNRMC_data != False:

                if GNRMC_data[0] == 'A':
                    gps_lat_origin.append(GNRMC_data[1])
                    gps_lat.append(GNRMC_data[1])
                    gps_lon_origin.append(GNRMC_data[3])
                    gps_lon.append(GNRMC_data[3])

                    GPS_Pak.ElectroMagnetic_Interference_Calibration(gps_lat)
                    GPS_Pak.ElectroMagnetic_Interference_Calibration(gps_lon)
                    GPS_Pak.Fix_Stalepoint(dt=dt, v_gain=v_gain, data_lon=gps_lon, data_lat=gps_lat,
                                           data_lon_origin=gps_lon_origin, data_lat_origin=gps_lat_origin,
                                           data_v_origin=v, data_v_direction_origin=v_direction)

                    # print(GNRMC_data[1], GNRMC_data[2], GNRMC_data[3], GNRMC_data[4])  # 经纬度
                    # print(GNRMC_data[5], GNRMC_data[6])  # 速度及航向角

                else:
                    print('GNRMC定位无效')
                    pass

            else:
                print("NMEA电文内无GNRMC电文")
                pass

        else:
            print("无NMEA电文")
            pass

    else:
        print("GPS串口无数据")
        pass

    data1 = GNRMC_data[3]
    data2 = GNRMC_data[1]
    # 将浮点数转换为保留小数点后六位的字符串
    formatted_data1 = f"{data1:.6f}"
    formatted_data2 = f"{data2:.6f}"

    # 返回逗号隔开的字符串
    return f"{formatted_data1},{formatted_data2}"


if __name__ == '__main__':
    print(getSelfGPS())

                    
    
