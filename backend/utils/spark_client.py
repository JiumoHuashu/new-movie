"""
Spark客户端工具类
"""
import subprocess
import os
from django.conf import settings


class SparkClient:
    """Spark操作客户端"""
    
    def __init__(self):
        self.spark_master = os.environ.get('SPARK_MASTER', 'local[*]')
        # Apache Spark 镜像路径是 /opt/spark，Bitnami 是 /opt/bitnami/spark
        self.spark_home = os.environ.get('SPARK_HOME', '/opt/spark')
    
    def submit_job(self, script_path, *args):
        """提交Spark作业"""
        spark_submit = os.path.join(self.spark_home, 'bin', 'spark-submit')
        if not os.path.exists(spark_submit):
            # 如果在容器中，可能路径不同
            spark_submit = 'spark-submit'
        
        cmd = [
            spark_submit,
            '--master', self.spark_master,
            '--driver-memory', '2g',
            '--executor-memory', '2g',
            script_path,
        ] + list(args)
        
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=3600  # 1小时超时
            )
            return {
                'success': result.returncode == 0,
                'stdout': result.stdout,
                'stderr': result.stderr,
            }
        except subprocess.TimeoutExpired:
            return {
                'success': False,
                'stdout': '',
                'stderr': 'Spark job timeout',
            }
        except Exception as e:
            return {
                'success': False,
                'stdout': '',
                'stderr': str(e),
            }



