#!/bin/bash

service supervisor stop
rm -f /etc/supervisor/conf.d/{daemon*,gunicorn}.conf
cp etc/supervisor/conf.d/* /etc/supervisor/conf.d
service supervisor start
