# Runs day 3's hardened image as two containers on your local Docker. No cloud account needed.
#   terraform init && terraform plan && terraform apply
terraform {
  required_version = ">= 1.6"
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}

provider "docker" {}

variable "app_image" {
  description = "Image to run (build it on day 3)"
  type        = string
  default     = "leaderboard:good"
  validation {
    condition     = !endswith(var.app_image, ":latest")
    error_message = "Use a specific tag or digest, not :latest."
  }
}

variable "secret_key" {
  description = "Marked sensitive: hidden in plan output, still in plain text in the state file."
  type        = string
  default     = "fake-terraform-secret-0000"
  sensitive   = true
}

resource "docker_network" "backend" {
  name = "prep-backend"
}

resource "docker_container" "app" {
  count = 2
  name  = "prep-app-${count.index}"
  image = var.app_image

  user          = "10001:10001"
  read_only     = true
  privileged    = false
  memory        = 128
  security_opts = ["no-new-privileges:true"]
  env           = ["SECRET_KEY=${var.secret_key}"]
  restart       = "on-failure"

  capabilities {
    drop = ["ALL"]
  }

  tmpfs = {
    "/data" = "rw,size=8m,uid=10001,gid=10001,mode=0700"
  }

  ports {
    internal = 8080
    external = 18080 + count.index
    ip       = "127.0.0.1" # localhost only
  }

  networks_advanced {
    name = docker_network.backend.name
  }
}

output "urls" {
  value = [for c in docker_container.app : "http://127.0.0.1:${c.ports[0].external}/health"]
}
