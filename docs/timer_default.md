控制台的触发器默认为测试环境，配置由Ci中环境变量改变yml中的值完成

              enable: ${env:TIMER_ENABLE}

而在ci中配置 了环境变量

    TIMER_ENABLE = false

需要更改为生产环境时，可在ci中进行更改。

    TIMER_ENABLE = true

