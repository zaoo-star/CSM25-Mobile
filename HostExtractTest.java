package com.winlator;
import java.io.*;
public class HostExtractTest {
 public static void main(String[] args) throws Exception {
  File installer = new File(args[0]), output = new File(args[2]);
  if (!CsmGameData.verify(installer)) throw new IOException("Wrong SHA");
  CsmGameData.install(installer, output,new FileInputStream(args[1]),(label, pct) -> {
    if (pct % 10 == 0) System.out.println(label+" "+pct);
  });
  if (!CsmGameData.ready(output)) throw new AssertionError("Missing installed game");
  System.out.println("Ready: "+new File(output,CsmGameData.EXE));
 }
}
