# ruleid: tf-docker-privileged-or-socket
resource "docker_container" "priv" {
  name       = "x"
  image      = "leaderboard:good"
  privileged = true
}

# ruleid: tf-docker-privileged-or-socket
resource "docker_container" "sock" {
  name  = "y"
  image = "leaderboard:good"
  volumes {
    host_path      = "/var/run/docker.sock"
    container_path = "/var/run/docker.sock"
  }
}

# ok: tf-docker-privileged-or-socket
resource "docker_container" "fine" {
  name       = "z"
  image      = "leaderboard:good"
  privileged = false
  read_only  = true
}
