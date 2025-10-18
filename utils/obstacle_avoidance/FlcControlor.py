import numpy as np
import skfuzzy as fuzz
import skfuzzy.control as ctrl


def flcControlor(l, m, r):
    # 设置输入输出变量的范围
    x_left_range = np.arange(-1, 2, 2)
    x_mid_range = np.arange(-1, 2, 2)
    x_right_range = np.arange(-1, 2, 2)
    y_instruction_range = np.arange(1, 301, 1)

    # 创建模糊控制变量
    x_left = ctrl.Antecedent(x_left_range, 'x_left')
    x_mid = ctrl.Antecedent(x_mid_range, 'x_mid')
    x_right = ctrl.Antecedent(x_right_range, 'x_right')
    y_instruction = ctrl.Consequent(y_instruction_range, 'instruction')

    # 定义模糊集和其隶属度函数
    x_left['NotExist'] = fuzz.trapmf(x_left_range, [-1, -1, -0.5, 0])
    x_left['Exist'] = fuzz.trapmf(x_left_range, [0, 0.5, 1, 1])
    x_mid['NotExist'] = fuzz.trapmf(x_mid_range, [-1, -1, -0.5, 0])
    x_mid['Exist'] = fuzz.trapmf(x_mid_range, [0, 0.5, 1, 1])
    x_right['NotExist'] = fuzz.trapmf(x_right_range, [-1, -1, -0.5, 0])
    x_right['Exist'] = fuzz.trapmf(x_right_range, [0, 0.5, 1, 1])
    y_instruction['left'] = fuzz.trimf(y_instruction_range, [0, 38, 75])
    y_instruction['leftMid'] = fuzz.trimf(y_instruction_range, [75, 100, 125])
    y_instruction['go'] = fuzz.trimf(y_instruction_range, [125, 150, 175])
    y_instruction['rightMid'] = fuzz.trimf(y_instruction_range, [175, 200, 225])
    y_instruction['right'] = fuzz.trimf(y_instruction_range, [225, 263, 300])
    y_instruction.defuzzify_method = 'mom'

    # 输出为left的规则
    rule0 = ctrl.Rule(antecedent=((x_left['NotExist'] & x_mid['Exist'] & x_right['NotExist']) |
                                  (x_left['NotExist'] & x_mid['Exist'] & x_right['Exist'])),
                      consequent=y_instruction['left'], label='rule0')
    # 输出为leftMid的规则
    rule1 = ctrl.Rule(antecedent=(x_left['NotExist'] & x_mid['NotExist'] & x_right['Exist']),
                      consequent=y_instruction['leftMid'], label='rule1')
    # 输出为go的规则
    rule2 = ctrl.Rule(antecedent=((x_left['NotExist'] & x_mid['NotExist'] & x_right['NotExist']) |
                                  (x_left['Exist'] & x_mid['NotExist'] & x_right['Exist']) |
                                  (x_left['Exist'] & x_mid['Exist'] & x_right['Exist'])),
                      consequent=y_instruction['go'], label='rule2')
    # 输出为rightMid的规则
    rule3 = ctrl.Rule(antecedent=(x_left['Exist'] & x_mid['NotExist'] & x_right['NotExist']),
                      consequent=y_instruction['rightMid'], label='rule3')
    # 输出为right的规则
    rule4 = ctrl.Rule(antecedent=(x_left['Exist'] & x_mid['Exist'] & x_right['NotExist']),
                      consequent=y_instruction['right'], label='rule4')
    system = ctrl.ControlSystem(rules=[rule0, rule1, rule2, rule3, rule4])
    sim = ctrl.ControlSystemSimulation(system)

    sim.input['x_left'] = l
    sim.input['x_mid'] = m
    sim.input['x_right'] = r
    sim.compute()  # 运行系统
    output_instruction = sim.output['instruction']
    instruction = ''
    # 将结果转换为具体的指令
    if l == 1 and m == 1 and r == 1:
        instruction = 'stop'
    else:
        if output_instruction == 38:
            instruction = 'left'
        elif output_instruction == 100:
            instruction = 'leftMid'
        elif output_instruction == 150:
            instruction = 'mid'
        elif output_instruction == 200:
            instruction = 'rightMid'
        elif output_instruction == 263:
            instruction = 'right'

    # 返回最终结果
    return instruction


if __name__ == '__main__':
    print(flcControlor(-1, -1, 1))