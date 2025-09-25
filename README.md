# SAM Annotator - Interactive Image Segmentation
This application allows for interactive segmentation of objects in images using Meta AI's Segment Anything Model (SAM).

You can sequentially open images from a folder, place positive (object) and negative (background) points, and then save the resulting masks.

### Features
Interactive Interface: Simple control using a mouse and keyboard.

Efficient Model: Uses sam_vit_b, which requires ~4 GB of VRAM and is well-suited for graphics cards with ~8 GB.

Docker Containerization: Guarantees simple deployment and identical environments.

Convenient Scripts: Bash scripts for building, running, and managing the Docker container.

Docker Hub Support: Ability to run the application from a pre-built image without local compilation.

### Repository Structure
```
sam-annotator/
├── app/                  # Application source code
│   └── main.py
├── data/                 # Data directory 
│   ├── images/           # Place source images here
│   └── masks/            # Masks will be saved here
├── models/               # Place model weights here
├── scripts/              # Bash scripts for management
│   ├── build.sh
│   ├── pull_and_run.sh
│   ├── push.sh
│   ├── run.sh
│   └── stop.sh
├── .gitignore            
├── docker-compose.yml    # Docker Compose configuration
└── Dockerfile            # Dockerfile build instructions
```
### 1. Prerequisites
* Linux System: The project uses X11 to display the GUI from Docker.

* NVIDIA GPU with > 8 GB VRAM.

* Docker installed

* NVIDIA Container Toolkit installed

* Git

### 2. Quick Start & Setup
**Step 1:** Clone the repository
```
git clone <URL of your repository>
cd sam-annotator
```
**Step 2:** Create necessary directories
The application expects a specific folder structure for data and models.
```
mkdir -p data/images data/masks models
```
**Step 3:** Download model weights
Download the weights for the ViT-Base model (sam_vit_b_01ec64.pth).
```
wget -P ./models [https://dl.fbaipublicfiles.com/segment_anything/sam_vit_b_01ec64.pth](https://dl.fbaipublicfiles.com/segment_anything/sam_vit_b_01ec64.pth)
```
Place the downloaded file in the ```./models/ directory```.

**Step 4:** Prepare images
Place your ```.jpg```, ```.png``` images in the ```./data/images/``` directory.

### 3. Usage
**Method 1:** Build and run the Docker image locally
This is the preferred method for the first run.

Make the scripts executable:
```
chmod +x ./scripts/*.sh
```
Run the application:
```
./scripts/run.sh
```
This script will execute the ```xhost +local:docker``` command, build the image (if it doesn't exist), and run the container.

**Method 2:** Run from a pre-built image on Docker Hub
This method is suitable if you have already built and uploaded the image to your repository on Docker Hub.

Edit docker-compose.yml:
Change the line image: ```yourdockerhub/sam-annotator:latest``` to your actual image

Run the application using the script:
```
./scripts/pull_and_run.sh
```
The script will try to pull the image from Docker Hub and run it.

How to work in the application
Application Window: Shows the current image.

* Left mouse click: Add a positive point (part of the object).

* Right mouse click: Add a negative point (background).

* s key: Save the current mask to the ./data/masks/ folder. The file name will be <original_name>_mask.png.

* n key: Go to the next image.

* c key: Clear all points on the current image.

* q key: Exit the application.

### 4. For Developers: Uploading the image to Docker Hub
If you have made changes and want to share the image:

Edit docker-compose.yml: Ensure that image: points to your repository.

Log in to Docker Hub:
```
docker login
```
Build and upload the image:
```
./scripts/push.sh
```