import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import download_models

def main():
    download_models.download_blip()

if __name__ == '__main__':
    main()
