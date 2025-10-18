import os
def getRootPath():
    current_path = os.path.dirname(os.path.abspath(__file__))
    root_path = os.path.dirname(current_path)
    return root_path

if __name__ == '__main__':
    print(getRootPath() + '\\1.txt')