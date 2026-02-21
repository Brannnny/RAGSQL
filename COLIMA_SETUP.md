# Colima Setup for RAGSQL

Colima is a lightweight alternative to Docker Desktop. Here's how to set it up on macOS 12.

## Issues and Solutions

### Issue 1: QEMU Not Found

Colima needs QEMU, but on macOS 12 you can't use Homebrew. Here are alternatives:

#### Option A: Use VZ (Virtualization Framework) - Apple Silicon Only

If you're on Apple Silicon (M1/M2/M3), use the native virtualization framework:

```bash
# Start Colima with VZ instead of QEMU
colima start --vm-type vz

# Or create a profile with VZ
colima start default --vm-type vz
```

#### Option B: Install QEMU Manually

Download QEMU binary directly (without Homebrew):

```bash
# Download QEMU for macOS
# Visit: https://www.qemu.org/download/#macos
# Or use a pre-built binary from: https://github.com/qemu/qemu/releases

# Extract and add to PATH
export PATH="/path/to/qemu/bin:$PATH"
```

#### Option C: Use Docker Desktop Instead

If Colima is too complex, Docker Desktop is easier:
- Download from: https://www.docker.com/products/docker-desktop/
- No additional dependencies needed

### Issue 2: Permission Errors

If you see "operation not permitted" errors:

```bash
# Create Colima directory manually
mkdir -p ~/.colima

# Or run with sudo (not recommended)
sudo colima start
```

## Complete Colima Setup

### Step 1: Install Colima (if not already installed)

```bash
# Using Homebrew (if available)
brew install colima docker docker-compose

# Or download binary from: https://github.com/abiosoft/colima/releases
```

### Step 2: Start Colima

**For Apple Silicon (M1/M2/M3):**
```bash
colima start --vm-type vz --cpu 4 --memory 8
```

**For Intel Mac:**
```bash
# First install QEMU (see options above)
colima start --vm-type qemu --cpu 4 --memory 8
```

### Step 3: Verify Docker is Working

```bash
# Set Docker context to Colima
docker context use colima

# Or set environment variable
export DOCKER_HOST="unix://$HOME/.colima/default/docker.sock"

# Test Docker
docker ps
docker --version
```

### Step 4: Use with RAGSQL

Once Colima is running, use RAGSQL normally:

```bash
# Start services
docker-compose up -d

# Or use Makefile
make setup
```

## Colima Configuration

### Create a Custom Profile

```bash
# Create profile with specific settings
colima start ragsql \
  --vm-type vz \
  --cpu 4 \
  --memory 8 \
  --disk 50

# Use the profile
colima start ragsql
```

### Useful Colima Commands

```bash
# Start Colima
colima start

# Stop Colima
colima stop

# Restart Colima
colima restart

# Check status
colima status

# View logs
colima logs

# Delete Colima instance
colima delete
```

## Troubleshooting

### Docker Context Issues

If `docker` commands don't work:

```bash
# List Docker contexts
docker context ls

# Use Colima context
docker context use colima

# Or set DOCKER_HOST
export DOCKER_HOST="unix://$HOME/.colima/default/docker.sock"
```

### Port Conflicts

If ports are already in use:

```bash
# Stop Colima
colima stop

# Start with different port mapping
colima start --network-address
```

### Memory Issues

Increase Colima memory:

```bash
# Stop Colima
colima stop

# Start with more memory
colima start --memory 16
```

## Alternative: Docker Desktop

If Colima is too complex, Docker Desktop is simpler:

1. Download from: https://www.docker.com/products/docker-desktop/
2. Install the .dmg
3. Launch Docker Desktop
4. Use RAGSQL normally

Docker Desktop includes:
- Docker daemon
- Docker Compose
- No additional setup needed

## Recommended Setup for macOS 12

**Easiest Option:** Docker Desktop
- No dependencies
- Works out of the box
- GUI for management

**Lightweight Option:** Colima with VZ (Apple Silicon only)
- Lower resource usage
- Command-line only
- Requires some setup

Choose based on your preference and system architecture!

