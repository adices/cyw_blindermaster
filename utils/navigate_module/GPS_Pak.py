import re
import math
import numpy as np

# 用于存储最新的GPS数据
latest_gps_data = {}

# 用于存储已处理的卫星编号
processed_sat_ids = set()

def GPS_Message(Data):

    decoded_data = Data.decode('utf-8', errors='ignore')  # 避免解码错误

    # 找到所有的$...*校验之间的数据
    matches = re.findall(r'\$(.*?)\*[\dA-F]{2}\r\n', decoded_data)

    # 处理匹配到的GPS数据
    for match in matches:
        type_of_sentence = match[0:5]  # NMEA语句的类型
        if type_of_sentence in [ "BDGSV", "GPGSV"]:
            sat_id = match.split(',')[2]  # 每个句子的第3个元素是卫星编号
            unique_id = type_of_sentence + "_" + sat_id  # 创建唯一标识
            if unique_id not in processed_sat_ids:  # 如果这个编号没有处理过
                processed_sat_ids.add(unique_id)  # 标记为已处理
                latest_gps_data[unique_id] = match  # 保存数据
        else:
            latest_gps_data[type_of_sentence] = match  # 其他类型的数据直接保存
    
    Type_NMEA = latest_gps_data.keys()  # 获取NMEA的所有类型，这里要求必须有包含GNRMC的语句
    '''
    for sentence in latest_gps_data.values():
        print(sentence)
    '''
    if "GNRMC" not in Type_NMEA:
        return False
    else:
        return latest_gps_data

PI = 3.1415926535897932384626
A = 6378245.0
EE = 0.00669342162296594323

def outOfChina(lat, lon):
    if (lon < 72.004 or lon > 137.8347):
        if (lat < 0.8293 or lat > 55.8271):
            return True
    return False

def transformLat(x, y):
    ret = -100.0 + 2.0 * x + 3.0 * y + 0.2* y * y + 0.1 * x * y + 0.2 *math.sqrt(abs(x))
    ret += (20.0 * math.sin(6.0 * x *PI) + 20.0 * math.sin(2.0 * x * PI)) * 2.0 / 3.0
    ret += (20.0 * math.sin(y * PI) +40.0 * math.sin(y / 3.0 * PI)) * 2.0 /3.0
    ret += (160.0 * math.sin(y / 12.0 *PI) + 320 * math.sin(y * PI /30.0)) * 2.0 / 3.0
    return ret

def transformLon(x, y):
    ret = 300.0 + x + 2.0 * y + 0.1 * x * x+ 0.1 * x * y + 0.1 * math.sqrt(abs(x))
    ret += (20.0 * math.sin(6.0 * x * PI) + 20.0 * math.sin(2.0 * x * PI)) * 2.0 / 3.0
    ret += (20.0 * math.sin(x * PI) +40.0 * math.sin(x / 3.0 * PI)) * 2.0 /3.0
    ret += (150.0 * math.sin(x / 12.0 * PI) + 300.0 * math.sin(x / 30.0 * PI)) * 2.0 / 3.0
    return ret

def gps84_to_gcj02(lat, lon):
    if (outOfChina(lat, lon)):
        return lat,lon
    dLat = transformLat(lon - 105.0,lat - 35.0)
    dLon = transformLon(lon - 105.0,lat - 35.0)
    radLat = lat / 180.0 * PI
    magic = math.sin(radLat)
    magic = 1 - EE * magic * magic
    sqrtMagic = math.sqrt(magic)
    dLat = (dLat * 180.0)/((A * (1 - EE))/(magic * sqrtMagic) * PI)
    dLon = (dLon * 180.0) / (A /sqrtMagic * math.cos(radLat) * PI)
    mgLat = lat + dLat
    mgLon = lon + dLon
    return mgLat, mgLon

def Gnrmc(Data):
    
    # 从格式化后最新的GPS电文数据提取 gnrmc 和 gpgsa 、bdgsa
    gnrmc_data = Data.get("GNRMC", "")
    #gpgsa_data = Data.get("GPGSA", "")
    #bdgsa_data = Data.get("BDGSA", "")
    #gnvtg_data = latest_gps_data.get("GNVTG", "")

    # 从GNRMC中提取位置信息
    if gnrmc_data:
        gnrmc_parts = gnrmc_data.split(',')
        if gnrmc_parts[2] !='V':              
            # gnrmc
            gnrmc_condition = gnrmc_parts[2]
            latitude = gnrmc_parts[3]
            lat_direction = gnrmc_parts[4]
            longitude = gnrmc_parts[5]
            long_direction = gnrmc_parts[6]
            speed_knots = float(gnrmc_parts[7])  # 速度，单位为节
            speed_direction = float(gnrmc_parts[8]) # 航向，单位为度
            date_str = gnrmc_parts[9]  # 日期字符串

            #                         度                              分化度                                  
            latitude=( int((float(latitude))/100) + ((float(latitude)/100-int((float(latitude)/100)))*100)/60 ) 
            longitude=( int((float(longitude))/100) + ((float(longitude)/100-int((float(longitude)/100)))*100)/60 ) 
            latitude , longitude = gps84_to_gcj02(latitude, longitude)
            gnrmc_data = (gnrmc_condition,latitude,lat_direction,longitude,long_direction,speed_knots,speed_direction,date_str)
            
            return gnrmc_data
        else:
            return False
    else:
        return False

def Bdgsa(Data):
    bdgsa_data = Data.get("BDGSA", "")
    if bdgsa_data:
        bdgsa_parts = bdgsa_data.split(',')
        if bdgsa_parts[2] !='1':
            # bdgsa
            bdgsa_data = (bdgsa_parts[2],bdgsa_parts[-3],bdgsa_parts[-2],bdgsa_parts[-1])
                          #                     3D              H                 V
            return bdgsa_data
        else:
            return False
    else:
        return False
    
EIC_Switch = False
def ElectroMagnetic_Interference_Calibration(Data,mark_value = 0.0,Threshold = 0.001):  # About 100m
    global EIC_Switch
    if len(Data) >= 2:
        if abs(Data[len(Data) - 1]-Data[len(Data) - 2]) > Threshold and EIC_Switch == False :
            mark_value=Data[len(Data) - 1]-Data[len(Data) - 2]
            EIC_Switch = True
        if EIC_Switch == True:
            if abs(Data[len(Data) - 1]-Data[len(Data) - 2]) < Threshold:
                mark_value = 0.0
                EIC_Switch = False
            elif abs(mark_value - (Data[len(Data) - 1] - Data[len(Data) - 2])) > Threshold:
                mark_value = Data[len(Data) - 1] - Data[len(Data) - 2]
            if EIC_Switch == True:
                Data[len(Data) - 1] = Data[len(Data) - 1] - mark_value

def Distance_Two_Position(Dirlat,Dirlon,lat,lon):
    delta_lat_m = (Dirlat - lat) / 0.00000899  # m 纬
    delta_lon_m = (Dirlon - lon) / 0.00001141 # m 经
    delta_position_m = (delta_lon_m**2 + delta_lat_m**2)**(1/2)
    
    return (delta_lat_m,delta_lon_m,delta_position_m)

def SinCos_Two_Position(Dirlat,Dirlon,Lat,Lon):
    
    delta_Dir_itself = Distance_Two_Position(Dirlat,Dirlon,Lat,Lon)
    
    delta_Road_lat_m = delta_Dir_itself[0]
    delta_Road_lon_m = delta_Dir_itself[1]
    delta_Road_position_m = delta_Dir_itself[2]
    
    # 特殊情况
    if delta_Road_position_m == 0:
        return (1,0,0)
    
    if delta_Road_lat_m == 0 and delta_Road_lon_m > 0:
        return (1,0,1)

    if delta_Road_lat_m == 0 and delta_Road_lon_m < 0:
        return (1,0,-1)

    if delta_Road_lat_m > 0 and delta_Road_lon_m == 0:
        return (1,1,0)

    if delta_Road_lat_m < 0 and delta_Road_lon_m == 0:
        return (1,-1,0)

    # 非特殊情况
    sin = delta_Road_lat_m /delta_Road_position_m
    cos = delta_Road_lon_m /delta_Road_position_m 
    
    return (1,sin, cos)

def Angle_Two_Position(Dirlat,Dirlon,Lat,Lon):
    delta_RoadExtend_RoadCenter = Distance_Two_Position(Dirlat,Dirlon,Lat,Lon)
    
    delta_Road_lat_m = delta_RoadExtend_RoadCenter[0]
    delta_Road_lon_m = delta_RoadExtend_RoadCenter[1]
    delta_Road_position_m = delta_RoadExtend_RoadCenter[2]
    
    # 特殊情况
    if delta_Road_position_m == 0:
        a = 0
        return a
    if delta_Road_lat_m == 0 and delta_Road_lon_m > 0:
        a = 90
        return a
    if delta_Road_lat_m == 0 and delta_Road_lon_m < 0:
        a = 270
        return a
    if delta_Road_lat_m > 0 and delta_Road_lon_m == 0:
        a = 0
        return a
    if delta_Road_lat_m < 0 and delta_Road_lon_m == 0:
        a = 180
        return a
    
    # 非特殊情况
 
    sin = delta_Road_lat_m / delta_Road_position_m 
    cos = delta_Road_lon_m / delta_Road_position_m 

    if sin > 0 and cos > 0:
        a = math.atan(delta_Road_lat_m / delta_Road_lon_m)
        a = 90 - (a / math.pi) * 180
    if sin < 0 and cos > 0:
        a = math.atan(-delta_Road_lat_m / delta_Road_lon_m)
        a = 90 + (a / math.pi) * 180
    if sin < 0 and cos < 0:
        a = math.atan(-delta_Road_lat_m / -delta_Road_lon_m)
        a = 270 - (a / math.pi) * 180
    if sin > 0 and cos < 0:
        a = math.atan(delta_Road_lat_m / -delta_Road_lon_m)
        a = 270 + (a / math.pi) * 180
    
    return a

If_Stale = False
data_StalePoint_Position = (0.0) * 3
data_StalePoint_v_direction = (0.0) * 3

def Fix_Stalepoint(dt,v_gain,data_lon, data_lat,data_lon_origin, data_lat_origin, data_v_origin, data_v_direction_origin):
    global If_Stale,data_StalePoint_Position,data_StalePoint_v_direction
    if len(data_lon_origin)>=3:
        # 判断是否为僵定点
        if data_lon_origin[len(data_lon_origin)-1]==data_lon_origin[len(data_lon_origin)-2] and data_lat_origin[len(data_lat_origin)-1]==data_lat_origin[len(data_lat_origin)-2] and data_v_origin[len(data_v_origin)-1]==data_v_origin[len(data_v_origin)-2] and data_v_direction_origin[len(data_v_direction_origin)-1]==data_v_direction_origin[len(data_v_direction_origin)-2]:
            # 判断是否为第一个僵定点
            if If_Stale == False:
                data_StalePoint_Position = Distance_Two_Position(data_lat_origin[len(data_lat_origin)-2],data_lon_origin[len(data_lon_origin)-2],data_lat_origin[len(data_lat_origin)-3],data_lon_origin[len(data_lon_origin)-3])  # 计算距离---后面计算速度
                data_StalePoint_v_direction= SinCos_Two_Position(data_lat_origin[len(data_lat_origin)-2],data_lon_origin[len(data_lon_origin)-2],data_lat_origin[len(data_lat_origin)-3],data_lon_origin[len(data_lon_origin)-3])  # 计算角度
                If_Stale = True

            x = np.array([
                [data_lon[len(data_lon)-2]],
                [data_lat[len(data_lat)-2]],
                [data_StalePoint_Position[2] /dt * v_gain ],
                [data_StalePoint_v_direction[0]]]
                ,dtype=float)

            A = np.array([
                [1, 0, data_StalePoint_v_direction[2] * dt * 0.00001141 , 0],
                [0, 1, data_StalePoint_v_direction[1] * dt * 0.00000899, 0],
                [0, 0, 1, 0],
                [0, 0, 0, 1]])

            x = np.dot(A,x)
            print(x)

            # 将预测点状态赋予僵定点
            data_lon[len(data_lon)-1] = x[0]
            data_lat[len(data_lon)-1] = x[1]

        else:
            If_Stale = False

# Command Of GPS

GPS_Save = b'\x24\x50\x43\x41\x53\x30\x30\x2a\x30\x31\x0d\x0a' # Run This Finally!

GPS_Baud_9600bps = b'\x24\x50\x43\x41\x53\x30\x31\x2c\x31\x2a\x31\x44\x0d\x0a'
GPS_Baud_19200bps = b'\x24\x50\x43\x41\x53\x30\x31\x2c\x32\x2a\x31\x45\x0d\x0a'
GPS_Baud_38400bps = b'\x24\x50\x43\x41\x53\x30\x31\x2c\x33\x2a\x31\x46\x0d\x0a'

GPS_Rate_Output_1Hz = b'\x24\x50\x43\x41\x53\x30\x32\x2c\x31\x30\x30\x30\x2a\x32\x45\x0d\x0a'
GPS_Rate_Output_2Hz = b'\x24\x50\x43\x41\x53\x30\x32\x2c\x35\x30\x30\x2a\x31\x41\x0d\x0a'
GPS_Rate_Output_4Hz = b'\x24\x50\x43\x41\x53\x30\x32\x2c\x32\x35\x30\x2a\x31\x38\x0d\x0a'
GPS_Rate_Output_5Hz = b'\x24\x50\x43\x41\x53\x30\x32\x2c\x32\x30\x30\x2a\x31\x44\x0d\x0a'
GPS_Rate_Output_10Hz = b'\x24\x50\x43\x41\x53\x30\x32\x2c\x31\x30\x30\x2a\x31\x45\x0d\x0a'

# 保存数据函数
import pickle

def save_data(file_name,list_or_dic):
    with open(file_name, "wb") as tf:
        pickle.dump(list_or_dic,tf)