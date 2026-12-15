;; probe_conv_cell.il — 打印转换后 cell 的器件 master 与尺寸（cell 名从命令行替换）
(let (cv)
  (setq cv (dbOpenCellViewByType "port_pilot" "CELLNAME" "schematic" "schematic" "r"))
  (if (null cv)
      (printf "PROBE: cell not found\n")
      (progn
        (printf "PROBE START\n")
        (foreach inst cv~>instances
          (when (rexMatchp "^M" inst~>name)
            (printf "%s master=%s/%s w=%L l=%L fingers=%L m=%L\n"
              inst~>name inst~>master~>libName inst~>master~>cellName
              (dbGet inst "w") (dbGet inst "l") (dbGet inst "fingers") (dbGet inst "m"))))
        (printf "PROBE DONE\n"))))
(exit)