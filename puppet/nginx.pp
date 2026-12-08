# AutoHealOps - Nginx Configuration Drift Management

file { '/etc/nginx/sites-available/default':
  ensure => file,
  source => 'file:///opt/autohealops/puppet/files/nginx-default',
  owner  => 'root',
  group  => 'root',
  mode   => '0644',
  notify => Exec['validate_and_reload_nginx'],
}

exec { 'validate_and_reload_nginx':
  command     => '/bin/systemctl reload nginx',
  refreshonly => true,
  onlyif      => '/usr/sbin/nginx -t',
  path        => ['/usr/bin', '/usr/sbin', '/bin'],
}
