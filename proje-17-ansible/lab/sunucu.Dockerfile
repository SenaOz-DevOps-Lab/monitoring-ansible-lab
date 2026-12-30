# Yeni alınmış boş bir Ubuntu sunucu gibi: sadece SSH, sudo ve Python var.
# Ansible kurulu değil; hedefte gerekmez.
FROM ubuntu:24.04
RUN apt-get update \
 && apt-get install -y --no-install-recommends openssh-server sudo python3 \
 && rm -rf /var/lib/apt/lists/* \
 && mkdir -p /run/sshd

# Ansible'ın bağlanacağı kullanıcı: root değil, gerektiğinde sudo kullanır.
RUN useradd --create-home --shell /bin/bash deploy \
 && echo 'deploy ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/deploy \
 && chmod 440 /etc/sudoers.d/deploy

# Parolayla giriş kapalı, sadece SSH anahtarı geçerli.
RUN printf '%s\n' \
  'PasswordAuthentication no' \
  'PermitRootLogin no' \
  'AuthorizedKeysFile /acik-anahtar/id_ed25519.pub' \
  > /etc/ssh/sshd_config.d/lab.conf

CMD ["/usr/sbin/sshd", "-D", "-e"]
