import { useRef, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { useUploadDataset } from '@/hooks/useDatasets';
import { Button } from '@/components/ui/button';
import { Upload } from 'lucide-react';

export function DatasetUpload() {
  const { t } = useTranslation();
  const uploadDataset = useUploadDataset();
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      setSelectedFile(file);
    }
  };

  const handleUpload = () => {
    if (!selectedFile) return;
    uploadDataset.mutate(selectedFile, {
      onSuccess: () => {
        setSelectedFile(null);
        if (fileInputRef.current) {
          fileInputRef.current.value = '';
        }
      },
    });
  };

  return (
    <div className="space-y-3">
      <input
        ref={fileInputRef}
        type="file"
        accept=".csv,.json"
        onChange={handleFileChange}
        className="block w-full text-sm text-muted-foreground file:mr-4 file:py-2 file:px-4 file:rounded-md file:border-0 file:text-sm file:font-semibold file:bg-primary file:text-primary-foreground hover:file:bg-primary/90 cursor-pointer"
      />
      <p className="text-xs text-muted-foreground">{t('datasets.fileTypes')}</p>
      {selectedFile && (
        <div className="flex items-center gap-3">
          <div className="flex-1 text-sm truncate">{selectedFile.name}</div>
          <Button
            onClick={handleUpload}
            disabled={uploadDataset.isPending}
            size="sm"
          >
            <Upload className="h-4 w-4 mr-2" />
            {uploadDataset.isPending ? t('common.loading') : t('common.upload')}
          </Button>
        </div>
      )}
      {uploadDataset.isError && (
        <p className="text-sm text-destructive">
          {uploadDataset.error.message || t('errors.generic')}
        </p>
      )}
    </div>
  );
}