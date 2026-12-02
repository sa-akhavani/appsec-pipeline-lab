# Wrong on purpose: scan it, don't apply it.
#   trivy config day4-cicd/terraform/bad
terraform {
  required_providers {
    docker = { source = "kreuzwerker/docker", version = "~> 3.0" }
    aws    = { source = "hashicorp/aws", version = "~> 6.0" }
  }
}

resource "docker_container" "app" {
  name       = "prep-bad"
  image      = "leaderboard:latest"
  privileged = true
  env        = ["SECRET_KEY=hardcoded-in-terraform"]
  ports {
    internal = 8080
    external = 8080 # every interface
  }
  volumes {
    host_path      = "/var/run/docker.sock"
    container_path = "/var/run/docker.sock"
  }
}

# The classic cloud mistakes, for the scanner to find.
resource "aws_s3_bucket" "builds" {
  bucket = "prep-game-builds"
}

resource "aws_s3_bucket_public_access_block" "builds" {
  bucket                  = aws_s3_bucket.builds.id
  block_public_acls       = false
  block_public_policy     = false
  ignore_public_acls      = false
  restrict_public_buckets = false
}

resource "aws_security_group" "ssh" {
  name = "prep-ssh"
  ingress {
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
}
